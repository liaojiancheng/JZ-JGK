import React from 'react';
import { Card, Table, Button, Input, Form, message, Tag } from 'antd';
import axios from 'axios';

const Users: React.FC = () => {
  const [form] = Form.useForm();
  const [loading, setLoading] = React.useState(false);

  const onFinish = async (v: any) => {
    setLoading(true);
    try {
      await axios.post('/api/auth/register', { username: v.username, password: v.password });
      message.success('用户创建成功');
      form.resetFields();
    } catch (e: any) {
      message.error(e.response?.data?.detail || '创建失败');
    }
    setLoading(false);
  };

  return <>
    <Card title="用户管理">
      <Table rowKey="id" dataSource={[{ username: 'admin', role: 'admin', created_at: '2026-05-28' }]}
        columns={[
          { title: '用户名', dataIndex: 'username' },
          { title: '角色', dataIndex: 'role', render: (v: string) => <Tag color="red">{v === 'admin' ? '管理员' : '普通用户'}</Tag> },
          { title: '创建时间', dataIndex: 'created_at' },
        ]} pagination={false} size="small" />
    </Card>
    <Card title="新增用户" style={{ marginTop: 16 }}>
      <Form form={form} layout="inline" onFinish={onFinish}>
        <Form.Item name="username" rules={[{ required: true }]}><Input placeholder="用户名" /></Form.Item>
        <Form.Item name="password" rules={[{ required: true }]}><Input.Password placeholder="密码" /></Form.Item>
        <Form.Item><Button type="primary" htmlType="submit" loading={loading}>注册</Button></Form.Item>
      </Form>
    </Card>
  </>;
};

export default Users;
