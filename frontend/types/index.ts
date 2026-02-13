// Lead types
export type LeadStatus =
  | 'new'
  | 'called'
  | 'interested'
  | 'not_interested'
  | 'scheduled'
  | 'converted'

export type PropertyType = 'apartment' | 'villa' | 'plot' | 'commercial' | 'other'

export interface Lead {
  id: string
  name: string
  phone: string
  email?: string
  status: LeadStatus
  budget_min?: number
  budget_max?: number
  property_type?: PropertyType
  preferred_location?: string
  timeline?: string
  campaign_id?: string
  source?: string
  notes?: string
  call_attempts: string
  last_called_at?: string
  next_call_at?: string
  created_at: string
  updated_at?: string
}

// Call types
export type CallStatus =
  | 'initiated'
  | 'ringing'
  | 'answered'
  | 'in_progress'
  | 'completed'
  | 'failed'
  | 'transferred'
  | 'no_answer'
  | 'busy'

export type CallOutcome =
  | 'interested'
  | 'not_interested'
  | 'callback'
  | 'wrong_number'
  | 'voicemail'
  | 'no_answer'
  | 'transferred'
  | 'scheduled'
  | 'incomplete'

export interface TranscriptMessage {
  speaker: 'ai' | 'customer'
  text: string
  timestamp: number
}

export interface Call {
  id: string
  lead_id?: string
  campaign_id?: string
  phone_number: string
  direction: 'outbound' | 'inbound'
  status: CallStatus
  outcome?: CallOutcome
  duration_seconds?: number
  recording_url?: string
  transcript?: TranscriptMessage[]
  collected_info?: Record<string, any>
  sentiment_score?: number
  transferred_to?: string
  transfer_reason?: string
  started_at?: string
  answered_at?: string
  ended_at?: string
  created_at: string
  lead_name?: string
}

// Campaign types
export type CampaignStatus = 'draft' | 'active' | 'paused' | 'completed' | 'archived'

export interface TimeSlot {
  start: string
  end: string
}

export interface ScheduleConfig {
  days: number[]
  slots: TimeSlot[]
}

export interface Campaign {
  id: string
  name: string
  description?: string
  status: CampaignStatus
  script_prompt?: string
  knowledge_base?: Record<string, any>
  schedule?: ScheduleConfig
  phone_numbers?: string[]
  daily_limit: number
  calls_made_today: number
  total_calls_made: number
  total_leads: number
  leads_called: number
  leads_interested: number
  meetings_scheduled: number
  start_date?: string
  end_date?: string
  created_at: string
  updated_at?: string
}

// Agent types
export type AgentStatus = 'online' | 'busy' | 'away' | 'offline'
export type AgentRole = 'admin' | 'manager' | 'agent'

export interface Agent {
  id: string
  name: string
  email: string
  phone?: string
  role: AgentRole
  status: AgentStatus
  is_active: boolean
  calls_handled: number
  calls_today: number
  avg_call_duration: number
  conversion_rate: number
  avg_rating: number
  last_active_at?: string
  created_at: string
}

// Transfer types
export interface Transfer {
  id: string
  call_id: string
  customer_name: string
  customer_phone: string
  interest_level: string
  conversation_summary: string
  collected_info: Record<string, any>
  transcript: TranscriptMessage[]
  status: 'pending' | 'accepted' | 'rejected' | 'timeout'
  created_at: string
}

// API Response types
export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  page_size: number
  total_pages: number
}
