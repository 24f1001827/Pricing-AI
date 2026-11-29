import { defineStore } from 'pinia'
import api from '@/services/api'

export const useReportsStore = defineStore('reports', {
  state: () => ({
    schedules: [],
    runs: [],
    preview: null,
    loading: false,
    previewLoading: false,
    sending: false,
  }),

  actions: {
    async fetchSchedules() {
      this.loading = true
      try {
        const res = await api.get('/reports/schedules')
        this.schedules = res.data?.schedules || []
      } finally {
        this.loading = false
      }
    },

    async createSchedule(payload) {
      const res = await api.post('/reports/schedules', payload)
      await this.fetchSchedules()
      return res.data
    },

    async updateSchedule(id, payload) {
      const res = await api.put(`/reports/schedules/${id}`, payload)
      await this.fetchSchedules()
      return res.data
    },

    async deleteSchedule(id) {
      await api.delete(`/reports/schedules/${id}`)
      await this.fetchSchedules()
    },

    async fetchRuns(scheduleId = null) {
      const url = scheduleId ? `/reports/schedules/${scheduleId}/runs` : '/reports/runs'
      const res = await api.get(url)
      this.runs = res.data?.runs || []
    },

    async fetchPreview(periodStart = null, periodEnd = null) {
      this.previewLoading = true
      try {
        const params = {}
        if (periodStart) params.period_start = periodStart
        if (periodEnd) params.period_end = periodEnd
        const res = await api.get('/reports/preview', { params })
        this.preview = res.data
        return res.data
      } finally {
        this.previewLoading = false
      }
    },

    async sendNow(payload) {
      this.sending = true
      try {
        const res = await api.post('/reports/send-now', payload)
        await Promise.all([this.fetchRuns(), this.fetchSchedules()])
        return res.data
      } finally {
        this.sending = false
      }
    },

    async downloadPreviewPdf(periodStart, periodEnd) {
      const params = {}
      if (periodStart) params.period_start = periodStart
      if (periodEnd) params.period_end = periodEnd
      const res = await api.get('/reports/preview/pdf', { params, responseType: 'blob' })
      const url = window.URL.createObjectURL(new Blob([res.data], { type: 'application/pdf' }))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', `pricing_report_${periodEnd || 'latest'}.pdf`)
      document.body.appendChild(link)
      link.click()
      link.remove()
      window.URL.revokeObjectURL(url)
    },

    async downloadRunPdf(runId, periodEnd) {
      const res = await api.get(`/reports/${runId}/pdf`, { responseType: 'blob' })
      const url = window.URL.createObjectURL(new Blob([res.data], { type: 'application/pdf' }))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', `pricing_report_${periodEnd || runId}.pdf`)
      document.body.appendChild(link)
      link.click()
      link.remove()
      window.URL.revokeObjectURL(url)
    },
  },
})
