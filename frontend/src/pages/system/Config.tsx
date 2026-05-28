import React from 'react';
import { Card, Descriptions, Tag } from 'antd';

const Config: React.FC = () => (
  <Card title="系统信息">
    <Descriptions bordered column={1} style={{ maxWidth: 600 }}>
      <Descriptions.Item label="系统名称">智能采购价格管控平台</Descriptions.Item>
      <Descriptions.Item label="版本"><Tag color="blue">V1.0.0</Tag></Descriptions.Item>
      <Descriptions.Item label="数据库">PostgreSQL 16 / SQLite (开发)</Descriptions.Item>
      <Descriptions.Item label="后端">FastAPI + SQLAlchemy Async + JWT</Descriptions.Item>
      <Descriptions.Item label="前端">React 18 + Ant Design 5 + Vite</Descriptions.Item>
      <Descriptions.Item label="AI 引擎">DeepSeek API (可选)</Descriptions.Item>
      <Descriptions.Item label="部署">Docker Compose</Descriptions.Item>
    </Descriptions>
  </Card>
);

export default Config;
