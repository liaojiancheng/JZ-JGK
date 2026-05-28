import React, { useEffect, useState } from 'react';
import { Table, Card, Tag, Button, Modal, Spin, Descriptions } from 'antd';
import { getMaterials, getMaterialCost, getPriceIndex } from '../../api/client';

const PricingModel: React.FC = () => {
  const [data, setData] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [indices, setIndices] = useState<any[]>([]);
  const [costDetail, setCostDetail] = useState<any>(null);
  const [costOpen, setCostOpen] = useState(false);

  useEffect(() => {
    (async () => {
      const [mats, idx] = await Promise.all([getMaterials(), getPriceIndex()]);
      setData(mats.filter((m: any) => m.reasonable_price));
      setIndices(idx);
      setLoading(false);
    })();
  }, []);

  const showCost = async (id: number) => {
    const d = await getMaterialCost(id);
    setCostDetail(d);
    setCostOpen(true);
  };

  const statusTag = (s: string) => {
    const m: Record<string, { color: string; text: string }> = {
      ok: { color: 'green', text: '合理' }, alert: { color: 'red', text: '异常' },
      high: { color: 'orange', text: '偏高' }, low: { color: 'blue', text: '偏低' },
    };
    return <Tag color={m[s]?.color}>{m[s]?.text || '-'}</Tag>;
  };

  const columns = [
    { title: '物资', dataIndex: 'name', render: (v: string, r: any) => <><strong>{v}</strong><br /><span style={{fontSize:12,color:'#999'}}>{r.specification}</span></> },
    { title: '合理成本', dataIndex: 'reasonable_price', render: (v: number) => v ? `¥${v}` : '-' },
    { title: '合理区间', render: (_: any, r: any) => `¥${r.reasonable_low} ~ ¥${r.reasonable_high}` },
    { title: '外部均价', dataIndex: 'external_avg', render: (v: number) => v ? `¥${v}` : '-' },
    { title: '状态', dataIndex: 'price_status', render: (v: string) => statusTag(v) },
    { title: '操作', render: (_: any, r: any) => <Button type="link" onClick={() => showCost(r.id)}>成本拆解</Button> },
  ];

  return <>
    <Card title="上游原料价格指数" style={{ marginBottom: 16 }}>
      <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap' }}>
        {indices.map(i => (
          <Card key={i.name} size="small" style={{ width: 180 }}>
            <div style={{ fontWeight: 600 }}>{i.name}</div>
            <div style={{ fontSize: 18, fontWeight: 700 }}>{i.current_price} <span style={{fontSize:11,color:'#999'}}>{i.unit}</span></div>
            <div style={{color: i.change_pct > 0 ? '#f5222d' : '#52c41a', fontSize: 12}}>
              {i.change_pct > 0 ? '↑' : '↓'} {Math.abs(i.change_pct)}% {i.trend === 'up' ? '📈' : '📉'}
            </div>
          </Card>
        ))}
      </div>
    </Card>

    <Card title="核价模型">
      {loading ? <Spin /> : <Table rowKey="id" columns={columns} dataSource={data} pagination={false} size="small" />}
    </Card>

    <Modal title="成本拆解" open={costOpen} onCancel={() => setCostOpen(false)} footer={null}>
      {costDetail && <>
        <p style={{ color: '#999', fontSize: 13 }}>{costDetail.formula_desc}</p>
        {costDetail.raw_materials?.map((r: any) => (
          <Descriptions key={r.name} bordered size="small" column={2} style={{ marginBottom: 8 }}>
            <Descriptions.Item label="原料">{r.name} ({r.current_price}{r.unit})</Descriptions.Item>
            <Descriptions.Item label="系数">{r.coefficient}</Descriptions.Item>
            <Descriptions.Item label="贡献">¥{r.contribution}</Descriptions.Item>
            <Descriptions.Item label="趋势">{r.trend === 'up' ? '📈' : '📉'}</Descriptions.Item>
          </Descriptions>
        ))}
        <Descriptions bordered size="small" column={1} style={{ marginTop: 8 }}>
          <Descriptions.Item label="加工费">¥{costDetail.fixed_cost}</Descriptions.Item>
          <Descriptions.Item label={<strong>合理成本</strong>}><strong style={{fontSize:18,color:'#1890ff'}}>¥{costDetail.reasonable_price}</strong></Descriptions.Item>
          <Descriptions.Item label="合理区间">¥{costDetail.range_low} ~ ¥{costDetail.range_high}</Descriptions.Item>
        </Descriptions>
      </>}
    </Modal>
  </>;
};

export default PricingModel;
