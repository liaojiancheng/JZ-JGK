import React, { useEffect, useState } from 'react';
import { Table, Card, Tag, Button, Space, message, Progress, Descriptions, Row, Col, Statistic } from 'antd';
import { ThunderboltOutlined, ReloadOutlined, CheckCircleOutlined, CloseCircleOutlined } from '@ant-design/icons';
import { getRawItems, runMatch, resetMatch } from '../../api/client';

const MatchEngine: React.FC = () => {
  const [items, setItems] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  const load = async () => { const d = await getRawItems(); setItems(d); };
  useEffect(() => { load(); }, []);

  const handleRun = async () => {
    setLoading(true);
    const res = await runMatch();
    message.success(`匹配完成: ${res.matched}/${res.total} 条成功`);
    await load();
    setLoading(false);
  };

  const handleReset = async () => { await resetMatch(); message.success('已重置'); await load(); };

  const matched = items.filter(i => i.match_status === 'matched');
  const ruleMatched = matched.filter(i => !i.match_method?.includes('AI'));
  const aiMatched = matched.filter(i => i.match_method?.includes('AI'));

  const columns = [
    { title: '原始名称', dataIndex: 'raw_name', ellipsis: true },
    { title: '平台', dataIndex: 'platform', width: 100 },
    { title: '匹配结果', render: (_: any, r: any) => r.match_status === 'matched'
      ? <span style={{ color: '#52c41a' }}>→ {r.matched_to || r.match_score}</span>
      : <Tag>待匹配</Tag> },
    { title: '匹配度', dataIndex: 'match_score', render: (v: number) => v ? <Progress percent={Math.round(v * 100)} size="small" /> : '-' },
    { title: '方式', render: (_: any, r: any) => r.match_method?.includes('AI')
      ? <Tag color="purple">AI匹配</Tag>
      : r.match_method ? <Tag color="blue">规则匹配</Tag> : '-' },
    { title: '状态', render: (_: any, r: any) => r.match_status === 'matched'
      ? <Tag color="green">已匹配</Tag> : <Tag color="orange">待处理</Tag> },
  ];

  return <>
    <Row gutter={16} style={{ marginBottom: 16 }}>
      <Col span={6}><Card><Statistic title="待匹配" value={items.length - matched.length} prefix={<CloseCircleOutlined />} valueStyle={{ color: '#fa8c16' }} /></Card></Col>
      <Col span={6}><Card><Statistic title="已匹配" value={matched.length} prefix={<CheckCircleOutlined />} valueStyle={{ color: '#52c41a' }} /></Card></Col>
      <Col span={6}><Card><Statistic title="规则匹配" value={ruleMatched.length} suffix={<span style={{fontSize:12,color:'#999'}}>免费</span>} /></Card></Col>
      <Col span={6}><Card><Statistic title="AI兜底" value={aiMatched.length} suffix={<span style={{fontSize:12,color:'#999'}}>API</span>} valueStyle={{ color: '#722ed1' }} /></Card></Col>
    </Row>

    <Card title="智能匹配引擎" extra={
      <Space>
        <Button icon={<ThunderboltOutlined />} type="primary" onClick={handleRun} loading={loading}>执行匹配</Button>
        <Button icon={<ReloadOutlined />} onClick={handleReset}>重置</Button>
      </Space>
    }>
      <Table rowKey="id" columns={columns} dataSource={items} pagination={false} size="small" />
    </Card>
  </>;
};

export default MatchEngine;
