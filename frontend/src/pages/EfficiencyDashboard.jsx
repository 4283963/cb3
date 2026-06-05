import React, { useState, useEffect } from 'react'
import {
  Table,
  Card,
  Row,
  Col,
  Statistic,
  Select,
  Button,
  Space,
  Tag,
  Avatar,
  message,
  Spin,
  Tooltip,
} from 'antd'
import {
  ReloadOutlined,
  TrophyOutlined,
  CodeOutlined,
  BugOutlined,
  RocketOutlined,
  ArrowUpOutlined,
  ArrowDownOutlined,
} from '@ant-design/icons'
import { efficiencyAPI } from '../api'

const { Option } = Select

const EfficiencyDashboard = () => {
  const [loading, setLoading] = useState(false)
  const [data, setData] = useState([])
  const [days, setDays] = useState(30)
  const [lastUpdated, setLastUpdated] = useState('')

  const fetchEfficiencyData = async () => {
    setLoading(true)
    try {
      const response = await efficiencyAPI.getEfficiency(days)
      setData(response.data.data)
      setLastUpdated(response.data.last_updated)
    } catch (error) {
      message.error('获取数据失败')
      console.error(error)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchEfficiencyData()
  }, [days])

  const handleRecalculate = async () => {
    setLoading(true)
    try {
      await efficiencyAPI.recalculate(days)
      message.success('排名已重新计算')
      fetchEfficiencyData()
    } catch (error) {
      message.error('重新计算失败')
    } finally {
      setLoading(false)
    }
  }

  const getRankColor = (rank) => {
    if (rank === 1) return '#ffd700'
    if (rank === 2) return '#c0c0c0'
    if (rank === 3) return '#cd7f32'
    return '#8c8c8c'
  }

  const getRankIcon = (rank) => {
    if (rank <= 3) {
      return <TrophyOutlined style={{ color: getRankColor(rank), fontSize: '20px' }} />
    }
    return <span style={{ color: getRankColor(rank), fontWeight: 'bold' }}>#{rank}</span>
  }

  const columns = [
    {
      title: '排名',
      dataIndex: 'rank',
      key: 'rank',
      width: 80,
      align: 'center',
      render: (rank) => (
        <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
          {getRankIcon(rank)}
        </div>
      ),
    },
    {
      title: '成员',
      dataIndex: 'name',
      key: 'name',
      width: 120,
      render: (name, record) => (
        <Space>
          <Avatar style={{ backgroundColor: '#1890ff' }}>
            {name.charAt(0)}
          </Avatar>
          <span>{name}</span>
        </Space>
      ),
    },
    {
      title: '代码贡献行数',
      dataIndex: 'total_lines',
      key: 'total_lines',
      width: 130,
      sorter: (a, b) => a.total_lines - b.total_lines,
      render: (value, record) => (
        <div>
          <div style={{ fontWeight: 'bold' }}>{value.toLocaleString()}</div>
          <div style={{ fontSize: '12px', color: '#8c8c8c' }}>
            <ArrowUpOutlined style={{ color: '#52c41a' }} /> +{record.total_lines_added.toLocaleString()}
            {' | '}
            <ArrowDownOutlined style={{ color: '#ff4d4f' }} /> -{record.total_lines_deleted.toLocaleString()}
          </div>
        </div>
      ),
    },
    {
      title: '提交次数',
      dataIndex: 'total_commits',
      key: 'total_commits',
      width: 100,
      align: 'center',
      sorter: (a, b) => a.total_commits - b.total_commits,
      render: (value) => (
        <Tag icon={<CodeOutlined />} color="blue">
          {value}
        </Tag>
      ),
    },
    {
      title: 'Bug 率',
      dataIndex: 'bug_rate',
      key: 'bug_rate',
      width: 100,
      align: 'center',
      sorter: (a, b) => a.bug_rate - b.bug_rate,
      render: (value) => {
        const color = value < 0.1 ? 'green' : value < 0.3 ? 'orange' : 'red'
        return (
          <Tag icon={<BugOutlined />} color={color}>
            {(value * 100).toFixed(1)}%
          </Tag>
        )
      },
    },
    {
      title: '解决 Bug 数',
      dataIndex: 'bugs_resolved',
      key: 'bugs_resolved',
      width: 110,
      align: 'center',
      sorter: (a, b) => a.bugs_resolved - b.bugs_resolved,
      render: (value) => (
        <span style={{ color: '#52c41a', fontWeight: 'bold' }}>{value}</span>
      ),
    },
    {
      title: '完成故事点',
      dataIndex: 'story_points_completed',
      key: 'story_points_completed',
      width: 110,
      align: 'center',
      sorter: (a, b) => a.story_points_completed - b.story_points_completed,
      render: (value) => (
        <Tag icon={<RocketOutlined />} color="purple">
          {value}
        </Tag>
      ),
    },
    {
      title: '综合得分',
      dataIndex: 'total_score',
      key: 'total_score',
      width: 120,
      align: 'center',
      sorter: (a, b) => a.total_score - b.total_score,
      defaultSortOrder: 'descend',
      render: (value) => (
        <div>
          <span style={{ 
            fontSize: '18px', 
            fontWeight: 'bold', 
            color: '#1890ff' 
          }}>
            {value.toFixed(1)}
          </span>
        </div>
      ),
    },
  ]

  const stats = {
    totalMembers: data.length,
    totalCommits: data.reduce((sum, item) => sum + item.total_commits, 0),
    totalLines: data.reduce((sum, item) => sum + item.total_lines, 0),
    avgBugRate: data.length > 0 
      ? (data.reduce((sum, item) => sum + item.bug_rate, 0) / data.length * 100).toFixed(1)
      : 0,
  }

  return (
    <div>
      <div style={{ marginBottom: 24, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h1 style={{ margin: 0 }}>🏆 团队卷王看板</h1>
        <Space>
          <Select
            value={days}
            onChange={setDays}
            style={{ width: 150 }}
          >
            <Option value={7}>最近 7 天</Option>
            <Option value={14}>最近 14 天</Option>
            <Option value={30}>最近 30 天</Option>
            <Option value={90}>最近 90 天</Option>
          </Select>
          <Tooltip title="重新计算排名">
            <Button
              icon={<ReloadOutlined />}
              onClick={handleRecalculate}
              loading={loading}
            >
              刷新数据
            </Button>
          </Tooltip>
        </Space>
      </div>

      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={6}>
          <Card>
            <Statistic
              title="团队成员"
              value={stats.totalMembers}
              suffix="人"
              prefix={<TrophyOutlined style={{ color: '#1890ff' }} />}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="总提交次数"
              value={stats.totalCommits}
              suffix="次"
              prefix={<CodeOutlined style={{ color: '#52c41a' }} />}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="总代码行数"
              value={stats.totalLines}
              suffix="行"
              prefix={<RocketOutlined style={{ color: '#722ed1' }} />}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="平均 Bug 率"
              value={stats.avgBugRate}
              suffix="%"
              prefix={<BugOutlined style={{ color: '#fa8c16' }} />}
              valueStyle={{ color: parseFloat(stats.avgBugRate) < 10 ? '#52c41a' : '#fa8c16' }}
            />
          </Card>
        </Col>
      </Row>

      <Card>
        <Spin spinning={loading}>
          <Table
            columns={columns}
            dataSource={data}
            rowKey="member_id"
            pagination={false}
            size="middle"
          />
        </Spin>
        {lastUpdated && (
          <div style={{ textAlign: 'right', marginTop: 16, color: '#8c8c8c', fontSize: 12 }}>
            最后更新: {new Date(lastUpdated).toLocaleString('zh-CN')}
          </div>
        )}
      </Card>
    </div>
  )
}

export default EfficiencyDashboard
