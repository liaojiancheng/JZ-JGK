import React, { useEffect, useState } from 'react';
import { Card, Row, Col, Statistic, Tag, List, Spin } from 'antd';
import { InboxOutlined, CheckCircleOutlined, WarningOutlined, AlertOutlined } from '@ant-design/icons';
import { getMaterials, getAlerts } from '../../api/client';

const Dashboard: React.FC = () => {
  const [loading, setLoading] = useState(true);
  const [stats, setStats] = useState({ total: 0, ok: 0, alerts: 0, high: 0, alertsList: [] as any[], categoryCount: {} as Record<string, number> });

  useEffect(() => {
    (async () => {
      const [mats, al] = await Promise.all([getMaterials(), getAlerts()]);
      const cats: Record<string, number> = {};
      mats.forEach((m: any) => { const h = m.hazard_class?.split('/')[0] || '其他'; cats[h] = (cats[h] || 0) + 1; });
      setStats({
        total: mats.length,
        ok: mats.filter((m: any) => m.price_status === 'ok').length,
        alerts: al.total,
        high: al.high,
        alertsList: al.alerts || [],
        categoryCount: cats,
      });
      setLoading(false);
    })();
  }, []);

  const colors = ['#1890ff','#52c41a','#fa8c16','#f5222d','#722ed1','#13c2c2','#eb2f96','#faad14'];

  if (loading) return <Spin size="large" style={{ display: 'block', margin: '80px auto' }} />;

  return <>
    <Row gutter={16} style={{ marginBottom: 24 }}>
      <Col span={6}><Card><Statistic title="物资总数" value={stats.total} prefix={<InboxOutlined />} valueStyle={{ color: '#1890ff' }} /></Card></Col>
      <Col span={6}><Card><Statistic title="价格合理" value={stats.ok} prefix={<CheckCircleOutlined />} valueStyle={{ color: '#52c41a' }} /></Card></Col>
      <Col span={6}><Card><Statistic title="预警总数" value={stats.alerts} prefix={<WarningOutlined />} valueStyle={{ color: '#fa8c16' }} /></Card></Col>
      <Col span={6}><Card><Statistic title="高风险预警" value={stats.high} prefix={<AlertOutlined />} valueStyle={{ color: '#f5222d' }} /></Card></Col>
    </Row>

    <Row gutter={16}>
      <Col span={10}>
        <Card title="物资品类分布">
          {Object.entries(stats.categoryCount).map(([k, v], i) => (
            <div key={k} style={{ display: 'flex', alignItems: 'center', marginBottom: 12, fontSize: 13 }}>
              <span style={{ width: 12, height: 12, borderRadius: 2, background: colors[i % colors.length], marginRight: 8 }}></span>
              <span style={{ flex: 1 }}>{k}</span>
              <strong>{v}</strong>
              <span style={{ color: '#999', marginLeft: 4 }}>种</span>
            </div>
          ))}
        </Card>
      </Col>
      <Col span={14}>
        <Card title="最近预警">
          <List dataSource={stats.alertsList.slice(0, 6)} renderItem={(a: any, i: number) => (
            <List.Item>
              <List.Item.Meta
                title={<>
                  <Tag color={a.severity === 'high' ? 'red' : a.severity === 'medium' ? 'orange' : 'blue'}>
                    {a.severity === 'high' ? '高' : a.severity === 'medium' ? '中' : '低'}
                  </Tag>
                  {a.material_name} · {a.rule}
                </>}
                description={a.detail?.substring(0, 50)}
              />
            </List.Item>
          )} />
        </Card>
      </Col>
    </Row>
  </>;
};

export default Dashboard;
