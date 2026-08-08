<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">Activity History</h2>
      <span class="badge badge-primary">{{ filteredLogs.length }} activities</span>
    </div>

    <div class="toolbar">
      <input v-model="search" type="text" class="form-input toolbar-search" placeholder="Search by book title, member name, code..." />
      <select v-model="typeFilter" class="form-select toolbar-filter">
        <option value="">All Activities</option>
        <option value="issued">Issued</option>
        <option value="returned">Returned</option>
        <option value="renewed">Renewed</option>
        <option value="reminder_sent">Reminder Sent</option>
      </select>
    </div>

    <div class="card">
      <div class="table-container">
        <table>
          <thead>
            <tr>
              <th>Date & Time</th>
              <th>Activity</th>
              <th>Book</th>
              <th>Member</th>
              <th>Details</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="log in filteredLogs" :key="log.id">
              <td>
                <div class="datetime-cell">
                  <span class="date-part">{{ formatDate(log.timestamp) }}</span>
                  <span class="time-part">{{ formatTime(log.timestamp) }}</span>
                </div>
              </td>
              <td>
                <span class="badge" :class="typeBadgeClass(log.type)">
                  {{ typeLabel(log.type) }}
                </span>
              </td>
              <td>
                <div class="entity-cell">
                  <span class="font-medium">{{ log.bookTitle }}</span>
                  <span class="text-light">{{ log.bookCode }}</span>
                </div>
              </td>
              <td>
                <div class="entity-cell">
                  <span class="font-medium">{{ log.memberName }}</span>
                  <span class="text-light">{{ log.memberCode }}</span>
                </div>
              </td>
              <td>
                <span class="details-text" :class="getLogDetailsClass(log)">{{ log.details }}</span>
              </td>
            </tr>
            <tr v-if="filteredLogs.length === 0">
              <td colspan="5">
                <div class="empty-state">
                  <div class="empty-state-icon">📋</div>
                  <p class="empty-state-text">No activity found</p>
                  <p class="empty-state-sub">{{ search || typeFilter ? 'Try adjusting filters.' : 'Activities will appear here as they happen.' }}</p>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useActivityLogStore } from '../../stores/activityLog'
import { useActivityLabels } from '../../composables/useActivityLabels'
import { useDateFormatting } from '../../composables/useDateFormatting'

const activityLog = useActivityLogStore()
const { getActivityBadgeClass, getActivityLabel, getDetailsClass } = useActivityLabels()
const { formatDate, formatTime } = useDateFormatting()

const search = ref('')
const typeFilter = ref('')

onMounted(async () => {
  await activityLog.fetchLogs()
})

const filteredLogs = computed(() => activityLog.getFilteredLogs(search.value, typeFilter.value))

function typeBadgeClass(type) {
  return getActivityBadgeClass(type)
}

function typeLabel(type) {
  return getActivityLabel(type)
}

function getLogDetailsClass(log) {
  return getDetailsClass(log)
}
</script>

<style scoped>
.toolbar { display: flex; gap: 12px; margin-bottom: 16px; flex-wrap: wrap; }
.toolbar-search { flex: 1; min-width: 280px; }
.toolbar-filter { width: 180px; }

.datetime-cell { display: flex; flex-direction: column; }
.date-part { font-weight: 500; font-size: 0.88rem; }
.time-part { font-size: 0.75rem; color: var(--text-light); }

.entity-cell { display: flex; flex-direction: column; }
.font-medium { font-weight: 500; font-size: 0.88rem; }
.text-light { font-size: 0.72rem; color: var(--text-light); }
.text-danger { color: var(--danger); font-weight: 500; }
.text-primary { color: var(--primary); font-weight: 500; }
.details-text { font-size: 0.85rem; }
</style>
