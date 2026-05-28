"""
AI 增强匹配模块 - DeepSeek API 兜底
当规则引擎无法匹配时，调用大模型进行智能识别
"""
import json
import os
import httpx

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_URL = "https://api.deepseek.com/v1/chat/completions"
AI_ENABLED = bool(DEEPSEEK_API_KEY)


async def ai_match(raw_name: str, catalog: list) -> dict | None:
    """
    AI 兜底匹配
    catalog: [{"id": 1, "name": "...", "cas_no": "...", "specification": "..."}]
    返回: {"material_id": 1, "name": "...", "score": 0.95, "reason": "..."}
    """
    if not AI_ENABLED:
        return None

    catalog_text = "\n".join(
        f'{{"id":{m["id"]},"name":"{m["name"]}","spec":"{m["specification"]}"}}'
        for m in catalog[:30]  # 限制长度
    )

    prompt = f"""你是化学品采购数据专家。请将以下原始物料名称匹配到目录。

原始名称: {raw_name}

可选目录:
{catalog_text}

规则:
1. 如果是同一个化学物质（不同命名/语言），返回 matched_id
2. 如果不确定或目录中没有，matched_id 返回 null
3. confidence: 0-1 之间的确信度

只返回 JSON，不要其他内容:
{{"matched_id": 1, "confidence": 0.95, "reason": "CAS匹配/品名相似"}}"""

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.post(
                DEEPSEEK_URL,
                json={
                    "model": "deepseek-chat",
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.1,
                    "max_tokens": 200,
                },
                headers={"Authorization": f"Bearer {DEEPSEEK_API_KEY}"},
            )
            data = resp.json()
            content = data["choices"][0]["message"]["content"]
            content = content.strip().removeprefix("```json").removesuffix("```").strip()
            result = json.loads(content)

            if result.get("matched_id") and result.get("confidence", 0) > 0.7:
                matched = next((m for m in catalog if m["id"] == result["matched_id"]), None)
                if matched:
                    return {
                        "material_id": result["matched_id"],
                        "material_name": matched["name"],
                        "score": round(result["confidence"], 3),
                        "method": f"AI匹配(deepseek) - {result.get('reason', '')}",
                        "specification": matched["specification"],
                    }
        return None
    except Exception:
        return None
