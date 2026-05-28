import React, { useEffect, useState } from 'react';
import { Table, Card, Tag, Button, Input, Select, Space, Modal, Descriptions, Row, Col, message } from 'antd';
import { SearchOutlined, ReloadOutlined, EyeOutlined } from '@ant-design/icons';
import { getMaterials, getMaterialDetail } from '../../api/client';

interface Material {
  id: number; name: string; cas_no: string; specification: string;
  hazard_class: string; internal_avg: number; external_avg: number;
  price_status: string; internal_count: number; external_count: number;
}

const MaterialsList: React.FC = () => {
  const [data, setData] = useState<Material[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchName, setSearchName] = useState('');
  const [searchHazard, setSearchHazard] = useState('');
  const [detail, setDetail] = useState<any>(null);
  const [detailOpen, setDetailOpen] = useState(false);

  const load = async () => {
    setLoading(true);
    const mats = await getMaterials();
    setData(mats);
    setLoading(false);
  };

  useEffect(() => { load(); }, []);

  const filtered = data.filter(m =>
    (!searchName || m.name.includes(searchName)) &&
    (!searchHazard || m.hazard_class.includes(searchHazard))
  );

  const showDetail = async (id: number) => {
    const d = await getMaterialDetail(id);
    setDetail(d);
    setDetailOpen(true);
  };

  const statusTag = (s: string) => {
    const map: Record<string, { color: string; text: string }> = {
      ok: { color: 'green', text: '合理' },
      alert: { color: 'red', text: '异常' },
      high: { color: 'orange', text: '偏高' },
      low: { color: 'blue', text: '偏低' },
    };
    const v = map[s] || { color: 'default', text: s || '-' };
    return <Tag color={v.color}>{v.text}</Tag>;
  };

  const columns = [
    { title: 'ID', dataIndex: 'id', width: 60 },
    { title: '品名', dataIndex: 'name', render: (v: string) => <strong>{v}</strong> },
    { title: 'CAS号', dataIndex: 'cas_no', render: (v: string) => <span style={{ fontFamily: 'monospace', fontSize: 12 }}>{v || '-'}</span> },
    { title: '规格', dataIndex: 'specification' },
    { title: '危险类别', dataIndex: 'hazard_class', width: 120 },
    { title: '内部均价', dataIndex: 'internal_avg', render: (v: number) => v ? `¥${v}` : '-' },
    { title: '外部均价', dataIndex: 'external_avg', render: (v: number) => v ? `¥${v}` : '-' },
    { title: '核价状态', dataIndex: 'price_status', render: (v: string) => statusTag(v) },
    { title: '操作', render: (_: any, r: Material) => (
      <Button type="link" icon={<EyeOutlined />} onClick={() => showDetail(r.id)}>详情</Button>
    )},
  ];

  return <>
    <Card style={{ marginBottom: 16 }}>
      <Space wrap>
        <Input placeholder="搜索品名/CAS号" value={searchName} onChange={e => setSearchName(e.target.value)}
          style={{ width: 200 }} prefix={<SearchOutlined />} allowClear
          onPressEnter={() => {}} />
        <Select placeholder="危险类别" value={searchHazard || undefined} onChange={v => setSearchHazard(v || '')} allowClear style={{ width: 150 }}
          options={['腐蚀品','易燃液体','氧化剂','剧毒品','办公耗材','劳保用品','实验耗材','有害'].map(v => ({ value: v, label: v }))} />
        <Button icon={<ReloadOutlined />} onClick={() => { setSearchName(''); setSearchHazard(''); }}>重置</Button>
      </Space>
      <div style={{ marginTop: 12, color: '#999', fontSize: 12 }}>
        共 {data.length} 条物资，当前筛选 {filtered.length} 条
      </div>
    </Card>

    <Card>
      <Table rowKey="id" columns={columns} dataSource={filtered} loading={loading} pagination={{ pageSize: 10, showTotal: t => `共 ${t} 条` }} size="small" />
    </Card>

    <Modal title="物资详情" open={detailOpen} onCancel={() => setDetailOpen(false)} width={800} footer={null}>
      {detail && <>
        <Descriptions bordered size="small" column={2}>
          <Descriptions.Item label="品名">{detail.material?.name}</Descriptions.Item>
          <Descriptions.Item label="CAS号">{detail.material?.cas_no || '-'}</Descriptions.Item>
          <Descriptions.Item label="规格">{detail.material?.specification}</Descriptions.Item>
          <Descriptions.Item label="危险类别">{detail.material?.hazard_class}</Descriptions.Item>
        </Descriptions>

        <Row gutter={16} style={{ marginTop: 16 }}>
          <Col span={12}>
            <h4>内部采购记录</h4>
            <Table rowKey="id" dataSource={detail.internal_prices} columns={[
              { title: '供应商', dataIndex: 'supplier' }, { title: '价格', dataIndex: 'price', render: (v: number) => `¥${v}` },
              { title: '日期', dataIndex: 'purchase_date' }, { title: '来源', dataIndex: 'source' },
            ]} size="small" pagination={false} />
          </Col>
          <Col span={12}>
            <h4>外部报价</h4>
            <Table rowKey="id" dataSource={detail.external_prices} columns={[
              { title: '平台', dataIndex: 'platform' }, { title: '价格', dataIndex: 'price', render: (v: number) => `¥${v}` },
              { title: '状态', render: (_: any, r: any) => r.anomaly ? <Tag color="red">异常</Tag> : <Tag color="green">正常</Tag> },
            ]} size="small" pagination={false} />
          </Col>
        </Row>
      </>}
    </Modal>
  </>;
};

export default MaterialsList;
