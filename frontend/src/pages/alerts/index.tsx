import React, { useEffect, useState } from 'react';
import { Table, Card, Tag, Row, Col, Statistic, Space, Button } from 'antd';
import { ReloadOutlined } from '@ant-design/icons';
import { getAlerts } from '../../api/client';

const AlertCenter: React.FC = () => {
  const [data, setData] = useState<any>({ total: 0, high: 0, medium: 0, by_rule: [], alerts: [] });
  const [loading, setLoading] = useState(true);

  const load = async () => { setLoading(true); setData(await getAlerts()); setLoading(false); };
  useEffect(() => { load(); }, []);

  const columns = [
    { title: '#', render: (_: any, __: any, i: number) => i + 1, width: 50 },
    { title: '严重度', render: (_: any, r: any) => <Tag color={r.severity === 'high' ? 'red' : r.severity === 'medium' ? 'orange' : 'blue'}>
      {r.severity === 'high' ? '高风险' : r.severity === 'medium' ? '注意' : '提示'}</Tag> },
    { title: '物资', dataIndex: 'material_name', render: (v: string) => <strong>{v}</strong> },
    { title: '规则', dataIndex: 'rule' },
    { title: '详情', dataIndex: 'detail', ellipsis: true },
    { title: '处置建议', dataIndex: 'suggestion', ellipsis: true, render: (v: string) => <span style={{ color: '#1890ff' }}>{v}</span> },
  ];

  return <>
    <Row gutter={16} style={{ marginBottom: 16 }}>
      <Col span={6}><Card><Statistic title="预警总数" value={data.total} /></Card></Col>
      <Col span={6}><Card><Statistic title="高风险" value={data.high} valueStyle={{ color: '#f5222d' }} /></Card></Col>
      <Col span={6}><Card><Statistic title="中风险" value={data.medium} valueStyle={{ color: '#fa8c16' }} /></Card></Col>
      {data.by_rule?.map((r: any) => (
        <Col span={6} key={r.rule}><Card><Statistic title={r.rule} value={r.count} /></Card></Col>
      ))}
    </Row>

    <Card title="预警列表" extra={<Button icon={<ReloadOutlined />} onClick={load}>刷新</Button>}>
      <Table rowKey={(_, i) => `${i}`} columns={columns} dataSource={data.alerts} loading={loading}
        pagination={false} size="small" />
    </Card>
  </>;
};

export default AlertCenter;
