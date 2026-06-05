import React, { useState, useEffect } from 'react'
import {
  Table,
  Card,
  Button,
  Space,
  InputNumber,
  message,
  Modal,
  Tag,
  Divider,
  Tooltip,
} from 'antd'
import {
  SaveOutlined,
  ReloadOutlined,
  QuestionCircleOutlined,
  InfoCircleOutlined,
} from '@ant-design/icons'
import { weightsAPI, efficiencyAPI } from '../api'

const WeightConfig = () => {
  const [loading, setLoading] = useState(false)
  const [weights, setWeights] = useState([])
  const [originalWeights, setOriginalWeights] = useState([])
  const [hasChanges, setHasChanges] = useState(false)

  const fetchWeights = async () => {
    setLoading(true)
    try {
      const response = await weightsAPI.getWeights()
      const data = response.data.data
      setWeights(data)
      setOriginalWeights(JSON.parse(JSON.stringify(data)))
      setHasChanges(false)
    } catch (error) {
      message.error('获取权重配置失败')
      console.error(error)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchWeights()
  }, [])

  useEffect(() => {
    const changed = weights.some((w, idx) => 
      originalWeights[idx] && w.weight !== originalWeights[idx].weight
    )
    setHasChanges(changed)
  }, [weights, originalWeights])

  const handleWeightChange = (id, value) => {
    setWeights(prev => 
      prev.map(w => w.id === id ? { ...w, weight: value } : w)
    )
  }

  const handleSave = async () => {
    Modal.confirm({
      title: '确认保存',
      content: '保存后将立即重新计算所有成员的效能排名，是否继续？',
      okText: '确认保存',
      cancelText: '取消',
      onOk: async () => {
        setLoading(true)
        try {
          const updateData = weights.map(w => ({
            metric_key: w.metric_key,
            weight: w.weight,
          }))
          await weightsAPI.updateWeights(updateData)
          message.success('权重配置已保存，正在重新计算排名...')
          
          await efficiencyAPI.recalculate(30)
          message.success('排名已更新！')
          
          await fetchWeights()
        } catch (error) {
          message.error('保存失败')
        } finally {
          setLoading(false)
        }
      },
    })
  }

  const handleReset = async () => {
    Modal.confirm({
      title: '重置权重',
      content: '确定要将所有指标权重重置为默认值吗？',
      okText: '确认重置',
      cancelText: '取消',
      okType: 'danger',
      onOk: async () => {
        setLoading(true)
        try {
          await weightsAPI.resetWeights()
          message.success('权重已重置为默认值')
          fetchWeights()
        } catch (error) {
          message.error('重置失败')
        } finally {
          setLoading(false)
        }
      },
    })
  }

  const getCategoryColor = (category) => {
    const colors = {
      code: 'blue',
      quality: 'green',
      task: 'purple',
    }
    return colors[category] || 'default'
  }

  const getCategoryName = (category) => {
    const names = {
      code: '代码贡献',
      quality: '代码质量',
      task: '任务完成',
    }
    return names[category] || category
  }

  const columns = [
    {
      title: '指标类别',
      dataIndex: 'category',
      key: 'category',
      width: 120,
      render: (category) => (
        <Tag color={getCategoryColor(category)}>
          {getCategoryName(category)}
        </Tag>
      ),
    },
    {
      title: '指标名称',
      dataIndex: 'metric_name',
      key: 'metric_name',
      width: 180,
      render: (name, record) => (
        <Space>
          <span style={{ fontWeight: 500 }}>{name}</span>
          <Tooltip title={record.description}>
            <QuestionCircleOutlined style={{ color: '#8c8c8c' }} />
          </Tooltip>
        </Space>
      ),
    },
    {
      title: '指标键值',
      dataIndex: 'metric_key',
      key: 'metric_key',
      width: 180,
      render: (key) => (
        <code style={{ background: '#f5f5f5', padding: '2px 8px', borderRadius: 4 }}>
          {key}
        </code>
      ),
    },
    {
      title: '权重值',
      dataIndex: 'weight',
      key: 'weight',
      width: 200,
      align: 'center',
      render: (weight, record) => (
        <Space>
          <InputNumber
            min={-100}
            max={100}
            step={0.1}
            value={weight}
            onChange={(value) => handleWeightChange(record.id, value)}
            style={{ width: 120 }}
          />
          <span style={{ color: '#8c8c8c' }}>分</span>
        </Space>
      ),
    },
    {
      title: '说明',
      dataIndex: 'description',
      key: 'description',
      ellipsis: true,
      render: (text) => (
        <Tooltip title={text}>
          <span style={{ color: '#8c8c8c' }}>{text}</span>
        </Tooltip>
      ),
    },
  ]

  return (
    <div>
      <div style={{ marginBottom: 24, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <h1 style={{ margin: 0 }}>⚙️ 绩效权重配置</h1>
          <p style={{ margin: '8px 0 0 0', color: '#8c8c8c' }}>
            调整各项指标的权重，保存后将实时重新计算全员的效能排名
          </p>
        </div>
        <Space>
          <Button
            icon={<ReloadOutlined />}
            onClick={handleReset}
            loading={loading}
          >
            重置默认
          </Button>
          <Button
            type="primary"
            icon={<SaveOutlined />}
            onClick={handleSave}
            loading={loading}
            disabled={!hasChanges}
          >
            保存配置
          </Button>
        </Space>
      </div>

      <Card
        style={{ marginBottom: 24 }}
        title={
          <Space>
            <InfoCircleOutlined style={{ color: '#1890ff' }} />
            权重计算说明
          </Space>
        }
      >
        <p style={{ marginBottom: 8 }}>
          <strong>综合得分计算公式：</strong>
        </p>
        <div style={{ 
          background: '#f5f5f5', 
          padding: 16, 
          borderRadius: 8,
          fontFamily: 'monospace',
          fontSize: 14,
        }}>
          综合得分 = 新增代码行数 × 新增行数权重
          <br />+ 删除代码行数 × 删除行数权重  
          <br />+ 提交次数 × 提交权重
          <br />+ 解决 Bug 数 × Bug 解决权重
          <br />+ 引入 Bug 数 × Bug 引入惩罚权重
          <br />+ 完成故事点 × 故事点权重
        </div>
        <Divider style={{ margin: '16px 0' }} />
        <p style={{ color: '#8c8c8c', fontSize: 13, margin: 0 }}>
          💡 提示：权重可以设置为负数作为惩罚项（如 Bug 引入惩罚）。
          调整权重后点击"保存配置"会立即更新所有成员的排名。
        </p>
      </Card>

      <Card>
        <Table
          columns={columns}
          dataSource={weights}
          rowKey="id"
          loading={loading}
          pagination={false}
          size="middle"
        />
      </Card>
    </div>
  )
}

export default WeightConfig
