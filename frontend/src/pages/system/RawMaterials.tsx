import React, { useEffect, useState } from 'react';
import { Table, Card, Button, Modal, Input, Select, Form, Tag, Space, message } from 'antd';
import { PlusOutlined, DeleteOutlined } from '@ant-design/icons';
import { getAdminRaw, saveAdminRaw, deleteAdminRaw } from '../../api/client';

const RawMaterials: React.FC = () => {
  const [data, setData] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [open, setOpen] = useState(false);
  const [form] = Form.useForm();

  const load = async () => { setLoading(true); setData(await getAdminRaw()); setLoading(false); };
  useEffect(() => { load(); }, []);

  const onSave = async () => {
    const v = form.getFieldsValue();
    await saveAdminRaw(v);
    message.success('保存成功');
    setOpen(false);
    form.resetFields();
    load();
  };

  const onDelete = async (id: number) => {
    await deleteAdminRaw(id);
    message.success('已删除');
    load();
  };

  const columns = [
    { title: '名称', dataIndex: 'name', render: (v: string) => <strong>{v}</strong> },
    { title: '单位', dataIndex: 'unit' },
    { title: '基准价', dataIndex: 'base_price' },
    { title: '当前价', dataIndex: 'current_price' },
    { title: '涨幅', render: (_: any, r: any) => {
      const pct = ((r.current_price - r.base_price) / r.base_price * 100).toFixed(1);
      return <span style={{ color: Number(pct) > 0 ? '#f5222d' : '#52c41a' }}>{Number(pct) > 0 ? '+' : ''}{pct}%</span>;
    }},
    { title: '趋势', dataIndex: 'trend', render: (v: string) => v === 'up' ? '📈 上涨' : v === 'down' ? '📉 下跌' : '➡ 稳定' },
    { title: '操作', render: (_: any, r: any) => <Button icon={<DeleteOutlined />} danger size="small" onClick={() => onDelete(r.id)}>删除</Button> },
  ];

  return <>
    <Card title="原料价格指数" extra={<Button type="primary" icon={<PlusOutlined />} onClick={() => setOpen(true)}>新增</Button>}>
      <Table rowKey="id" columns={columns} dataSource={data} loading={loading} pagination={false} size="small" />
    </Card>
    <Modal title="新增原料" open={open} onOk={onSave} onCancel={() => setOpen(false)}>
      <Form form={form} layout="vertical">
        <Form.Item name="name" label="名称" rules={[{ required: true }]}><Input /></Form.Item>
        <Form.Item name="unit" label="单位" rules={[{ required: true }]}><Input placeholder="元/吨" /></Form.Item>
        <Form.Item name="base_price" label="基准价" rules={[{ required: true }]}><Input type="number" /></Form.Item>
        <Form.Item name="current_price" label="当前价" rules={[{ required: true }]}><Input type="number" /></Form.Item>
        <Form.Item name="trend" label="趋势"><Select options={[{ value: 'up', label: '上涨' }, { value: 'down', label: '下跌' }, { value: 'stable', label: '稳定' }]} /></Form.Item>
      </Form>
    </Modal>
  </>;
};

export default RawMaterials;
