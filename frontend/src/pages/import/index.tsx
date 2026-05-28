import React, { useState } from 'react';
import { Card, Upload, Button, Steps, Row, Col, Statistic, Table, Tag, Space, Alert } from 'antd';
import { InboxOutlined, CheckCircleOutlined, LinkOutlined, WarningOutlined } from '@ant-design/icons';
import { importCsv } from '../../api/client';

const { Dragger } = Upload;

const DataImport: React.FC = () => {
  const [step, setStep] = useState(0);
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const handleUpload = async (file: File) => {
    setLoading(true);
    try {
      const res = await importCsv(file);
      setResult(res);
      setStep(1);
    } catch {
      setStep(2);
    }
    setLoading(false);
    return false;
  };

  return <>
    <Steps current={step} style={{ marginBottom: 24 }} items={[
      { title: '上传文件', description: '选择CSV文件' },
      { title: '匹配入库', description: '智能匹配处理' },
      { title: '完成', description: '查看结果' },
    ]} />

    {step === 0 && (
      <Card>
        <Dragger accept=".csv" beforeUpload={handleUpload} showUploadList={false} disabled={loading}>
          <p className="ant-upload-drag-icon"><InboxOutlined /></p>
          <p>点击或拖拽 CSV 文件上传</p>
          <p style={{ color: '#999', fontSize: 12 }}>支持列名: name/品名, price/价格, platform/平台, cas/CAS号, spec/规格</p>
        </Dragger>
        {loading && <Alert style={{ marginTop: 16 }} message="处理中..." type="info" showIcon />}
      </Card>
    )}

    {step >= 1 && result && (
      <>
        <Row gutter={16} style={{ marginBottom: 16 }}>
          <Col span={6}><Card><Statistic title="导入成功" value={result.imported} prefix={<CheckCircleOutlined />} valueStyle={{ color: '#52c41a' }} /></Card></Col>
          <Col span={6}><Card><Statistic title="匹配成功" value={result.matched} prefix={<LinkOutlined />} valueStyle={{ color: '#1890ff' }} /></Card></Col>
          <Col span={6}><Card><Statistic title="未匹配" value={result.unmatched} prefix={<WarningOutlined />} valueStyle={{ color: '#fa8c16' }} /></Card></Col>
          <Col span={6}><Card><Statistic title="新预警" value={result.new_alerts} valueStyle={{ color: '#f5222d' }} /></Card></Col>
        </Row>
        <Space>
          <Button type="primary" onClick={() => { setStep(0); setResult(null); }}>继续导入</Button>
        </Space>
      </>
    )}
  </>;
};

export default DataImport;
