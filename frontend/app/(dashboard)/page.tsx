'use client'

import { useQuery } from '@tanstack/react-query'
import {
  Phone,
  Users,
  Calendar,
  TrendingUp,
  Clock,
  CheckCircle
} from 'lucide-react'
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  BarChart,
  Bar
} from 'recharts'

// Stat Card Component
function StatCard({
  title,
  value,
  change,
  icon: Icon,
  color
}: {
  title: string
  value: string | number
  change?: string
  icon: any
  color: string
}) {
  return (
    <div className="bg-white rounded-xl shadow-sm p-6">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm text-gray-500">{title}</p>
          <p className="text-2xl font-bold mt-1">{value}</p>
          {change && (
            <p className="text-sm text-green-600 mt-1">{change}</p>
          )}
        </div>
        <div className={`p-3 rounded-lg ${color}`}>
          <Icon className="h-6 w-6 text-white" />
        </div>
      </div>
    </div>
  )
}

export default function DashboardPage() {
  // Fetch overview data
  const { data: overview } = useQuery({
    queryKey: ['analytics', 'overview'],
    queryFn: async () => {
      const res = await fetch('/api/analytics/overview')
      return res.json()
    },
  })

  // Fetch call volume data
  const { data: callVolume } = useQuery({
    queryKey: ['analytics', 'calls'],
    queryFn: async () => {
      const res = await fetch('/api/analytics/calls?period=daily')
      return res.json()
    },
  })

  // Mock data for demo
  const mockOverview = overview || {
    calls_today: 245,
    interested_today: 48,
    meetings_today: 12,
    active_campaigns: 3,
    total_leads: 1520,
    avg_call_duration: 42,
    conversion_rate: 19.6
  }

  const mockCallData = callVolume?.data || [
    { date: '2026-01-30', total: 180, interested: 35 },
    { date: '2026-01-31', total: 210, interested: 42 },
    { date: '2026-02-01', total: 195, interested: 38 },
    { date: '2026-02-02', total: 225, interested: 45 },
    { date: '2026-02-03', total: 240, interested: 50 },
    { date: '2026-02-04', total: 230, interested: 46 },
    { date: '2026-02-05', total: 245, interested: 48 },
  ]

  const peakHoursData = [
    { hour: '9AM', calls: 15, rate: 45 },
    { hour: '10AM', calls: 28, rate: 52 },
    { hour: '11AM', calls: 45, rate: 68 },
    { hour: '12PM', calls: 52, rate: 72 },
    { hour: '1PM', calls: 48, rate: 70 },
    { hour: '2PM', calls: 25, rate: 48 },
    { hour: '3PM', calls: 20, rate: 42 },
    { hour: '4PM', calls: 22, rate: 45 },
    { hour: '5PM', calls: 30, rate: 55 },
    { hour: '6PM', calls: 55, rate: 75 },
    { hour: '7PM', calls: 58, rate: 78 },
    { hour: '8PM', calls: 45, rate: 65 },
  ]

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-900 mb-6">Dashboard</h1>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <StatCard
          title="Calls Today"
          value={mockOverview.calls_today}
          change="+12% from yesterday"
          icon={Phone}
          color="bg-blue-500"
        />
        <StatCard
          title="Interested Leads"
          value={mockOverview.interested_today}
          icon={Users}
          color="bg-green-500"
        />
        <StatCard
          title="Meetings Scheduled"
          value={mockOverview.meetings_today}
          icon={Calendar}
          color="bg-purple-500"
        />
        <StatCard
          title="Conversion Rate"
          value={`${mockOverview.conversion_rate}%`}
          icon={TrendingUp}
          color="bg-orange-500"
        />
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        {/* Call Volume Chart */}
        <div className="bg-white rounded-xl shadow-sm p-6">
          <h2 className="text-lg font-semibold mb-4">Call Volume (7 Days)</h2>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={mockCallData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" tickFormatter={(d) => d.slice(5)} />
              <YAxis />
              <Tooltip />
              <Line
                type="monotone"
                dataKey="total"
                stroke="#3b82f6"
                strokeWidth={2}
                name="Total Calls"
              />
              <Line
                type="monotone"
                dataKey="interested"
                stroke="#10b981"
                strokeWidth={2}
                name="Interested"
              />
            </LineChart>
          </ResponsiveContainer>
        </div>

        {/* Peak Hours Chart */}
        <div className="bg-white rounded-xl shadow-sm p-6">
          <h2 className="text-lg font-semibold mb-4">Peak Hours Performance</h2>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={peakHoursData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="hour" />
              <YAxis yAxisId="left" orientation="left" stroke="#3b82f6" />
              <YAxis yAxisId="right" orientation="right" stroke="#10b981" />
              <Tooltip />
              <Bar yAxisId="left" dataKey="calls" fill="#3b82f6" name="Calls" />
              <Bar yAxisId="right" dataKey="rate" fill="#10b981" name="Answer Rate %" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Quick Stats */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Active Campaigns */}
        <div className="bg-white rounded-xl shadow-sm p-6">
          <h2 className="text-lg font-semibold mb-4">Active Campaigns</h2>
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="font-medium">Premium Properties Q1</p>
                <p className="text-sm text-gray-500">2,500 leads</p>
              </div>
              <span className="px-2 py-1 text-xs bg-green-100 text-green-700 rounded-full">
                Active
              </span>
            </div>
            <div className="flex items-center justify-between">
              <div>
                <p className="font-medium">Villa Campaign - West Zone</p>
                <p className="text-sm text-gray-500">800 leads</p>
              </div>
              <span className="px-2 py-1 text-xs bg-green-100 text-green-700 rounded-full">
                Active
              </span>
            </div>
            <div className="flex items-center justify-between">
              <div>
                <p className="font-medium">New Launch - Sector 42</p>
                <p className="text-sm text-gray-500">1,200 leads</p>
              </div>
              <span className="px-2 py-1 text-xs bg-yellow-100 text-yellow-700 rounded-full">
                Paused
              </span>
            </div>
          </div>
        </div>

        {/* Recent Activity */}
        <div className="bg-white rounded-xl shadow-sm p-6">
          <h2 className="text-lg font-semibold mb-4">Recent Activity</h2>
          <div className="space-y-4">
            <div className="flex items-start gap-3">
              <CheckCircle className="h-5 w-5 text-green-500 mt-0.5" />
              <div>
                <p className="text-sm">Meeting scheduled with Rahul Sharma</p>
                <p className="text-xs text-gray-500">2 min ago</p>
              </div>
            </div>
            <div className="flex items-start gap-3">
              <Phone className="h-5 w-5 text-blue-500 mt-0.5" />
              <div>
                <p className="text-sm">Call transferred to Amit (Agent)</p>
                <p className="text-xs text-gray-500">5 min ago</p>
              </div>
            </div>
            <div className="flex items-start gap-3">
              <Users className="h-5 w-5 text-purple-500 mt-0.5" />
              <div>
                <p className="text-sm">500 new leads imported</p>
                <p className="text-xs text-gray-500">15 min ago</p>
              </div>
            </div>
          </div>
        </div>

        {/* Agent Status */}
        <div className="bg-white rounded-xl shadow-sm p-6">
          <h2 className="text-lg font-semibold mb-4">Agent Status</h2>
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="h-2.5 w-2.5 rounded-full bg-green-500" />
                <span>Amit Kumar</span>
              </div>
              <span className="text-sm text-gray-500">12 calls today</span>
            </div>
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="h-2.5 w-2.5 rounded-full bg-green-500" />
                <span>Priya Singh</span>
              </div>
              <span className="text-sm text-gray-500">8 calls today</span>
            </div>
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="h-2.5 w-2.5 rounded-full bg-yellow-500" />
                <span>Raj Patel</span>
              </div>
              <span className="text-sm text-gray-500">On call</span>
            </div>
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="h-2.5 w-2.5 rounded-full bg-gray-300" />
                <span>Neha Gupta</span>
              </div>
              <span className="text-sm text-gray-500">Offline</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
