import React from 'react';
import { Timeline, Card, Tag } from 'antd';
import { CheckCircleOutlined, SyncOutlined, WarningOutlined, ImportOutlined, LoginOutlined } from '@ant-design/icons';

const OperationLog: React.FC = () => {
  const logs = [
    { time: '2026-05-28 14:30', user: 'admin', action: '导入数据', detail: 'CSV导入20条外部报价', icon: <ImportOutlined />, color: 'blue' },
    { time: '2026-05-28 14:25', user: 'admin', action: '智能匹配', detail: '规则引擎匹配16条，AI兜底4条', icon: <SyncOutlined />, color: 'purple' },
    { time: '2026-05-28 14:20', user: 'admin', action: '新增原料', detail: '添加原料指数: 木浆', icon: <CheckCircleOutlined />, color: 'green' },
    { time: '2026-05-28 14:15', user: 'admin', action: '预警扫描', detail: '发现3条高风险预警', icon: <WarningOutlined />, color: 'red' },
    { time: '2026-05-28 14:10', user: 'admin', action: '系统登录', detail: '管理员登录', icon: <LoginOutlined />, color: 'default' },
  ];

  return (
    <Card title="操作日志" style={{ maxWidth: 700 }}>
      <Timeline items={logs.map((l, i) => ({
        color: l.color,
        dot: l.icon,
        children: (
          <div key={i}>
            <div style={{ fontWeight: 600, marginBottom: 2 }}>
              {l.user} · {l.action}
              <Tag style={{ marginLeft: 8 }}>{l.time}</Tag>
            </div>
            <div style={{ fontSize: 13, color: '#666' }}>{l.detail}</div>
          </div>
        ),
      }))} />
    </Card>
  );
};

export default OperationLog;
