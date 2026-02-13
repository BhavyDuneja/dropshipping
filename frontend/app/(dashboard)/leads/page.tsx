'use client'

import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import {
  Search,
  Filter,
  Plus,
  Upload,
  MoreVertical,
  Phone,
  Mail,
  ChevronLeft,
  ChevronRight
} from 'lucide-react'

// Lead status badge colors
const statusColors: Record<string, string> = {
  new: 'bg-blue-100 text-blue-700',
  called: 'bg-gray-100 text-gray-700',
  interested: 'bg-green-100 text-green-700',
  not_interested: 'bg-red-100 text-red-700',
  scheduled: 'bg-purple-100 text-purple-700',
  converted: 'bg-emerald-100 text-emerald-700',
}

export default function LeadsPage() {
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState<string>('')
  const [page, setPage] = useState(1)
  const queryClient = useQueryClient()

  // Fetch leads
  const { data: leadsData, isLoading } = useQuery({
    queryKey: ['leads', { page, search, status: statusFilter }],
    queryFn: async () => {
      const params = new URLSearchParams({
        page: page.toString(),
        page_size: '20',
      })
      if (search) params.set('search', search)
      if (statusFilter) params.set('status', statusFilter)

      const res = await fetch(`/api/leads?${params}`)
      return res.json()
    },
  })

  // Mock data for demo
  const mockLeads = leadsData?.items || [
    {
      id: '1',
      name: 'Rahul Sharma',
      phone: '+919876543210',
      email: 'rahul@email.com',
      status: 'interested',
      budget_min: 5000000,
      budget_max: 8000000,
      property_type: 'apartment',
      created_at: '2026-02-04T10:30:00Z',
    },
    {
      id: '2',
      name: 'Priya Patel',
      phone: '+919876543211',
      email: 'priya@email.com',
      status: 'new',
      budget_min: 10000000,
      budget_max: 15000000,
      property_type: 'villa',
      created_at: '2026-02-05T09:15:00Z',
    },
    {
      id: '3',
      name: 'Amit Kumar',
      phone: '+919876543212',
      email: 'amit@email.com',
      status: 'scheduled',
      budget_min: 3000000,
      budget_max: 5000000,
      property_type: 'apartment',
      created_at: '2026-02-03T14:20:00Z',
    },
    {
      id: '4',
      name: 'Neha Singh',
      phone: '+919876543213',
      email: null,
      status: 'not_interested',
      budget_min: null,
      budget_max: null,
      property_type: null,
      created_at: '2026-02-02T11:45:00Z',
    },
    {
      id: '5',
      name: 'Vikram Reddy',
      phone: '+919876543214',
      email: 'vikram@email.com',
      status: 'called',
      budget_min: 7000000,
      budget_max: 10000000,
      property_type: 'plot',
      created_at: '2026-02-01T16:30:00Z',
    },
  ]

  const formatBudget = (min?: number, max?: number) => {
    if (!min && !max) return '-'
    const formatNum = (n: number) => {
      if (n >= 10000000) return `${(n / 10000000).toFixed(1)} Cr`
      if (n >= 100000) return `${(n / 100000).toFixed(1)} L`
      return n.toLocaleString()
    }
    if (min && max) return `${formatNum(min)} - ${formatNum(max)}`
    if (min) return `${formatNum(min)}+`
    return `Up to ${formatNum(max!)}`
  }

  return (
    <div>
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Leads</h1>

        <div className="flex gap-2">
          <button className="flex items-center gap-2 px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50">
            <Upload className="h-4 w-4" />
            Import CSV
          </button>
          <button className="flex items-center gap-2 px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700">
            <Plus className="h-4 w-4" />
            Add Lead
          </button>
        </div>
      </div>

      {/* Filters */}
      <div className="bg-white rounded-xl shadow-sm p-4 mb-6">
        <div className="flex flex-col sm:flex-row gap-4">
          {/* Search */}
          <div className="relative flex-1">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-gray-400" />
            <input
              type="text"
              placeholder="Search by name, phone, or email..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
            />
          </div>

          {/* Status Filter */}
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
          >
            <option value="">All Status</option>
            <option value="new">New</option>
            <option value="called">Called</option>
            <option value="interested">Interested</option>
            <option value="not_interested">Not Interested</option>
            <option value="scheduled">Scheduled</option>
            <option value="converted">Converted</option>
          </select>
        </div>
      </div>

      {/* Leads Table */}
      <div className="bg-white rounded-xl shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50 border-b">
              <tr>
                <th className="text-left px-6 py-3 text-xs font-medium text-gray-500 uppercase">
                  Name
                </th>
                <th className="text-left px-6 py-3 text-xs font-medium text-gray-500 uppercase">
                  Contact
                </th>
                <th className="text-left px-6 py-3 text-xs font-medium text-gray-500 uppercase">
                  Status
                </th>
                <th className="text-left px-6 py-3 text-xs font-medium text-gray-500 uppercase">
                  Budget
                </th>
                <th className="text-left px-6 py-3 text-xs font-medium text-gray-500 uppercase">
                  Property Type
                </th>
                <th className="text-left px-6 py-3 text-xs font-medium text-gray-500 uppercase">
                  Created
                </th>
                <th className="text-right px-6 py-3 text-xs font-medium text-gray-500 uppercase">
                  Actions
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {mockLeads.map((lead: any) => (
                <tr key={lead.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4">
                    <span className="font-medium text-gray-900">{lead.name}</span>
                  </td>
                  <td className="px-6 py-4">
                    <div className="flex flex-col gap-1">
                      <span className="flex items-center gap-1 text-sm text-gray-600">
                        <Phone className="h-3 w-3" />
                        {lead.phone}
                      </span>
                      {lead.email && (
                        <span className="flex items-center gap-1 text-sm text-gray-500">
                          <Mail className="h-3 w-3" />
                          {lead.email}
                        </span>
                      )}
                    </div>
                  </td>
                  <td className="px-6 py-4">
                    <span
                      className={`px-2 py-1 text-xs font-medium rounded-full ${
                        statusColors[lead.status] || 'bg-gray-100 text-gray-700'
                      }`}
                    >
                      {lead.status.replace('_', ' ')}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-sm text-gray-600">
                    {formatBudget(lead.budget_min, lead.budget_max)}
                  </td>
                  <td className="px-6 py-4 text-sm text-gray-600 capitalize">
                    {lead.property_type || '-'}
                  </td>
                  <td className="px-6 py-4 text-sm text-gray-500">
                    {new Date(lead.created_at).toLocaleDateString()}
                  </td>
                  <td className="px-6 py-4 text-right">
                    <button className="p-1 hover:bg-gray-100 rounded">
                      <MoreVertical className="h-4 w-4 text-gray-500" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Pagination */}
        <div className="flex items-center justify-between px-6 py-4 border-t">
          <p className="text-sm text-gray-500">
            Showing {mockLeads.length} of {leadsData?.total || mockLeads.length} leads
          </p>
          <div className="flex items-center gap-2">
            <button
              onClick={() => setPage((p) => Math.max(1, p - 1))}
              disabled={page === 1}
              className="p-2 border border-gray-300 rounded-lg disabled:opacity-50"
            >
              <ChevronLeft className="h-4 w-4" />
            </button>
            <span className="px-3 py-1 text-sm">
              Page {page} of {leadsData?.total_pages || 1}
            </span>
            <button
              onClick={() => setPage((p) => p + 1)}
              disabled={page >= (leadsData?.total_pages || 1)}
              className="p-2 border border-gray-300 rounded-lg disabled:opacity-50"
            >
              <ChevronRight className="h-4 w-4" />
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}
