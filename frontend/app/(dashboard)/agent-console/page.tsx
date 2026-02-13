'use client'

import { useState, useEffect } from 'react'
import {
  Phone,
  PhoneOff,
  Mic,
  MicOff,
  User,
  Clock,
  MessageSquare,
  CheckCircle,
  XCircle,
  AlertCircle
} from 'lucide-react'

// Mock transfer data
const mockTransfer = {
  id: '1',
  customer_name: 'Rahul Sharma',
  customer_phone: '+919876543210',
  interest_level: 'high',
  conversation_summary: 'Looking for 3BHK apartment in Sector 50, budget 80L-1Cr, ready to visit this week',
  collected_info: {
    budget: '80 Lakhs - 1 Crore',
    property_type: 'Apartment',
    location: 'Sector 50',
    timeline: 'Immediate',
  },
  transcript: [
    { speaker: 'ai', text: 'Hello, am I speaking with Rahul Sharma?', timestamp: 0 },
    { speaker: 'customer', text: 'Haan, bol rahe hain', timestamp: 3 },
    { speaker: 'ai', text: 'Namaste Rahul ji, main Ridhima bol rahi hoon Green BackMedia se. Hum premium properties offer kar rahe hain. Kya aapko 2 minute hain?', timestamp: 5 },
    { speaker: 'customer', text: 'Haan batao, main interested hun', timestamp: 12 },
    { speaker: 'ai', text: 'That\'s wonderful! Aap konse area mein property dhundh rahe hain?', timestamp: 15 },
    { speaker: 'customer', text: 'Sector 50 ya uske aas paas. 3BHK chahiye', timestamp: 20 },
    { speaker: 'ai', text: 'Great choice! Budget kya hai aapka?', timestamp: 25 },
    { speaker: 'customer', text: 'Around 80 lakhs to 1 crore', timestamp: 28 },
  ],
  created_at: new Date().toISOString(),
}

export default function AgentConsolePage() {
  const [status, setStatus] = useState<'online' | 'busy' | 'offline'>('offline')
  const [transfer, setTransfer] = useState<typeof mockTransfer | null>(null)
  const [callActive, setCallActive] = useState(false)
  const [muted, setMuted] = useState(false)
  const [callDuration, setCallDuration] = useState(0)

  // Simulate incoming transfer after going online
  useEffect(() => {
    if (status === 'online' && !transfer) {
      const timer = setTimeout(() => {
        setTransfer(mockTransfer)
      }, 3000)
      return () => clearTimeout(timer)
    }
  }, [status, transfer])

  // Call duration timer
  useEffect(() => {
    if (callActive) {
      const interval = setInterval(() => {
        setCallDuration((d) => d + 1)
      }, 1000)
      return () => clearInterval(interval)
    }
  }, [callActive])

  const formatDuration = (seconds: number) => {
    const mins = Math.floor(seconds / 60)
    const secs = seconds % 60
    return `${mins}:${secs.toString().padStart(2, '0')}`
  }

  const handleAccept = () => {
    setStatus('busy')
    setCallActive(true)
    setCallDuration(0)
  }

  const handleReject = () => {
    setTransfer(null)
  }

  const handleEndCall = () => {
    setCallActive(false)
    setTransfer(null)
    setStatus('online')
    setCallDuration(0)
  }

  return (
    <div className="max-w-6xl mx-auto">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Agent Console</h1>

        {/* Status Selector */}
        <div className="flex items-center gap-4">
          <span className="text-sm text-gray-500">Status:</span>
          <select
            value={status}
            onChange={(e) => setStatus(e.target.value as any)}
            disabled={callActive}
            className={`px-4 py-2 rounded-lg border font-medium ${
              status === 'online'
                ? 'bg-green-100 border-green-300 text-green-700'
                : status === 'busy'
                ? 'bg-yellow-100 border-yellow-300 text-yellow-700'
                : 'bg-gray-100 border-gray-300 text-gray-700'
            }`}
          >
            <option value="offline">Offline</option>
            <option value="online">Online</option>
            <option value="busy">Busy</option>
          </select>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Left Panel - Transfer Info / Call Interface */}
        <div className="space-y-6">
          {/* Status Card */}
          {status === 'offline' && (
            <div className="bg-white rounded-xl shadow-sm p-8 text-center">
              <div className="w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <Phone className="h-8 w-8 text-gray-400" />
              </div>
              <h2 className="text-xl font-semibold text-gray-700 mb-2">
                You're Offline
              </h2>
              <p className="text-gray-500 mb-4">
                Go online to receive customer transfers from the AI agent
              </p>
              <button
                onClick={() => setStatus('online')}
                className="px-6 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700"
              >
                Go Online
              </button>
            </div>
          )}

          {status === 'online' && !transfer && (
            <div className="bg-white rounded-xl shadow-sm p-8 text-center">
              <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4 animate-pulse">
                <Phone className="h-8 w-8 text-green-600" />
              </div>
              <h2 className="text-xl font-semibold text-gray-700 mb-2">
                Waiting for Transfers
              </h2>
              <p className="text-gray-500">
                You'll be notified when AI transfers an interested customer
              </p>
            </div>
          )}

          {/* Incoming Transfer */}
          {transfer && !callActive && (
            <div className="bg-white rounded-xl shadow-sm p-6 border-2 border-green-500 animate-pulse">
              <div className="flex items-center gap-3 mb-4">
                <AlertCircle className="h-6 w-6 text-green-600" />
                <span className="text-lg font-semibold text-green-700">
                  Incoming Transfer
                </span>
              </div>

              <div className="flex items-center gap-4 mb-4">
                <div className="w-12 h-12 bg-primary-100 rounded-full flex items-center justify-center">
                  <User className="h-6 w-6 text-primary-600" />
                </div>
                <div>
                  <p className="font-semibold text-gray-900">{transfer.customer_name}</p>
                  <p className="text-sm text-gray-500">{transfer.customer_phone}</p>
                </div>
                <span className="ml-auto px-3 py-1 bg-green-100 text-green-700 text-sm font-medium rounded-full">
                  High Interest
                </span>
              </div>

              <div className="bg-gray-50 rounded-lg p-4 mb-4">
                <p className="text-sm font-medium text-gray-700 mb-2">Summary:</p>
                <p className="text-gray-600">{transfer.conversation_summary}</p>
              </div>

              <div className="flex gap-3">
                <button
                  onClick={handleAccept}
                  className="flex-1 flex items-center justify-center gap-2 px-4 py-3 bg-green-600 text-white rounded-lg hover:bg-green-700 font-medium"
                >
                  <CheckCircle className="h-5 w-5" />
                  Accept Call
                </button>
                <button
                  onClick={handleReject}
                  className="flex-1 flex items-center justify-center gap-2 px-4 py-3 border border-red-300 text-red-600 rounded-lg hover:bg-red-50 font-medium"
                >
                  <XCircle className="h-5 w-5" />
                  Reject
                </button>
              </div>
            </div>
          )}

          {/* Active Call */}
          {callActive && transfer && (
            <div className="bg-white rounded-xl shadow-sm p-6">
              <div className="text-center mb-6">
                <div className="w-20 h-20 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
                  <User className="h-10 w-10 text-green-600" />
                </div>
                <h2 className="text-xl font-semibold">{transfer.customer_name}</h2>
                <p className="text-gray-500">{transfer.customer_phone}</p>
                <div className="flex items-center justify-center gap-2 mt-2 text-green-600">
                  <Clock className="h-4 w-4" />
                  <span className="font-mono">{formatDuration(callDuration)}</span>
                </div>
              </div>

              {/* Call Controls */}
              <div className="flex justify-center gap-4">
                <button
                  onClick={() => setMuted(!muted)}
                  className={`p-4 rounded-full ${
                    muted ? 'bg-red-100 text-red-600' : 'bg-gray-100 text-gray-600'
                  } hover:opacity-80`}
                >
                  {muted ? <MicOff className="h-6 w-6" /> : <Mic className="h-6 w-6" />}
                </button>
                <button
                  onClick={handleEndCall}
                  className="p-4 rounded-full bg-red-600 text-white hover:bg-red-700"
                >
                  <PhoneOff className="h-6 w-6" />
                </button>
              </div>
            </div>
          )}

          {/* Collected Info */}
          {transfer && (
            <div className="bg-white rounded-xl shadow-sm p-6">
              <h3 className="font-semibold text-gray-900 mb-4">
                Information Collected by AI
              </h3>
              <div className="grid grid-cols-2 gap-4">
                {Object.entries(transfer.collected_info).map(([key, value]) => (
                  <div key={key}>
                    <p className="text-xs text-gray-500 uppercase">{key}</p>
                    <p className="font-medium text-gray-900">{value}</p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Right Panel - Transcript */}
        {transfer && (
          <div className="bg-white rounded-xl shadow-sm p-6">
            <div className="flex items-center gap-2 mb-4">
              <MessageSquare className="h-5 w-5 text-gray-500" />
              <h3 className="font-semibold text-gray-900">Conversation Transcript</h3>
            </div>

            <div className="space-y-4 max-h-[500px] overflow-y-auto">
              {transfer.transcript.map((msg, idx) => (
                <div
                  key={idx}
                  className={`flex ${msg.speaker === 'ai' ? 'justify-start' : 'justify-end'}`}
                >
                  <div
                    className={`max-w-[80%] rounded-lg px-4 py-2 ${
                      msg.speaker === 'ai'
                        ? 'bg-gray-100 text-gray-800'
                        : 'bg-primary-100 text-primary-800'
                    }`}
                  >
                    <p className="text-xs font-medium mb-1 opacity-70">
                      {msg.speaker === 'ai' ? 'AI (Ridhima)' : 'Customer'}
                    </p>
                    <p>{msg.text}</p>
                  </div>
                </div>
              ))}
            </div>

            {/* Quick Notes */}
            {callActive && (
              <div className="mt-4 pt-4 border-t">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Quick Notes
                </label>
                <textarea
                  placeholder="Add notes during the call..."
                  className="w-full p-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                  rows={3}
                />
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
