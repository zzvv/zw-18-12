<template>
  <div>
    <el-tabs v-model="activeTab">
      <el-tab-pane label="司机列表" name="list">
        <div class="toolbar">
          <el-button type="primary" @click="openDialog()" v-if="userStore.isAdmin || userStore.userInfo?.role === 'dispatcher'">新增司机</el-button>
        </div>
        <el-table :data="list" size="small" border>
          <el-table-column prop="name" label="姓名" width="100" />
          <el-table-column prop="phone" label="电话" width="130" />
          <el-table-column prop="license_no" label="驾驶证号" width="170" />
          <el-table-column prop="license_type" label="准驾车型" width="90" />
          <el-table-column prop="expiry_date" label="到期日期" width="110">
            <template #default="{ row }">{{ fmtDate(row.expiry_date) }}</template>
          </el-table-column>
          <el-table-column prop="safety_score" label="安全评分" width="90" />
          <el-table-column prop="entry_date" label="入职日期" width="110">
            <template #default="{ row }">{{ fmtDate(row.entry_date) }}</template>
          </el-table-column>
          <el-table-column label="操作" width="140">
            <template #default="{ row }">
              <el-button size="small" text @click="openDialog(row)">编辑</el-button>
              <el-button size="small" text type="danger" @click="remove(row.id)">禁用</el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>

      <el-tab-pane label="工作量统计" name="stats">
        <div class="toolbar">
          <el-date-picker
            v-model="filterMonth"
            type="month"
            placeholder="选择月份"
            value-format="YYYY-MM"
            @change="loadWorkloadStats"
            style="width: 180px; margin-right: 12px;"
          />
          <el-select
            v-model="filterDriverId"
            placeholder="选择司机"
            clearable
            @change="loadWorkloadStats"
            style="width: 180px; margin-right: 12px;"
          >
            <el-option
              v-for="d in list"
              :key="d.id"
              :label="d.name"
              :value="d.id"
            />
          </el-select>
          <el-button type="success" @click="handleExport">导出 CSV</el-button>
        </div>

        <el-row :gutter="16" class="summary-row">
          <el-col :span="4">
            <el-card shadow="hover" class="summary-card">
              <div class="summary-value">{{ summary.totalOrders }}</div>
              <div class="summary-label">总完成单数</div>
            </el-card>
          </el-col>
          <el-col :span="5">
            <el-card shadow="hover" class="summary-card">
              <div class="summary-value">{{ summary.totalMileage }} 公里</div>
              <div class="summary-label">总行驶里程</div>
            </el-card>
          </el-col>
          <el-col :span="5">
            <el-card shadow="hover" class="summary-card">
              <div class="summary-value">{{ summary.totalFuelAmount }} 升</div>
              <div class="summary-label">总加油量</div>
            </el-card>
          </el-col>
          <el-col :span="5">
            <el-card shadow="hover" class="summary-card">
              <div class="summary-value">¥ {{ summary.totalFuelCost }}</div>
              <div class="summary-label">总油费</div>
            </el-card>
          </el-col>
          <el-col :span="5">
            <el-card shadow="hover" class="summary-card">
              <div class="summary-value">{{ summary.avgConsumption }} 升/百公里</div>
              <div class="summary-label">平均油耗</div>
            </el-card>
          </el-col>
        </el-row>

        <el-table :data="workloadStats" size="small" border style="margin-top: 16px;">
          <el-table-column prop="driver_name" label="司机姓名" width="100" />
          <el-table-column prop="driver_phone" label="联系电话" width="130" />
          <el-table-column prop="completed_orders" label="完成单数" width="100" sortable>
            <template #default="{ row }">
              <el-tag type="primary" size="small">{{ row.completed_orders }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="total_mileage" label="总里程(公里)" width="120" sortable />
          <el-table-column prop="total_fuel_amount" label="总加油量(升)" width="120" sortable>
            <template #default="{ row }">{{ Number(row.total_fuel_amount).toFixed(2) }}</template>
          </el-table-column>
          <el-table-column prop="total_fuel_cost" label="总油费(元)" width="110" sortable>
            <template #default="{ row }">{{ Number(row.total_fuel_cost).toFixed(2) }}</template>
          </el-table-column>
          <el-table-column prop="avg_fuel_consumption" label="平均油耗(升/百公里)" width="150" sortable>
            <template #default="{ row }">{{ Number(row.avg_fuel_consumption).toFixed(2) }}</template>
          </el-table-column>
          <el-table-column prop="safety_score" label="安全评分" width="100" sortable>
            <template #default="{ row }">
              <el-tag v-if="row.safety_score >= 90" type="success" size="small">{{ row.safety_score }}</el-tag>
              <el-tag v-else-if="row.safety_score >= 70" type="warning" size="small">{{ row.safety_score }}</el-tag>
              <el-tag v-else type="danger" size="small">{{ row.safety_score }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="month" label="统计月份" width="110" />
        </el-table>
      </el-tab-pane>
    </el-tabs>

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑司机' : '新增司机'" width="520px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="姓名"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="电话"><el-input v-model="form.phone" /></el-form-item>
        <el-form-item label="驾驶证号"><el-input v-model="form.license_no" /></el-form-item>
        <el-form-item label="准驾车型"><el-input v-model="form.license_type" /></el-form-item>
        <el-form-item label="领证日期"><el-date-picker v-model="form.issue_date" type="date" value-format="YYYY-MM-DDTHH:mm:ss" style="width: 100%" /></el-form-item>
        <el-form-item label="到期日期"><el-date-picker v-model="form.expiry_date" type="date" value-format="YYYY-MM-DDTHH:mm:ss" style="width: 100%" /></el-form-item>
        <el-form-item label="入职日期"><el-date-picker v-model="form.entry_date" type="date" value-format="YYYY-MM-DDTHH:mm:ss" style="width: 100%" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { listDrivers, createDriver, updateDriver, deleteDriver, getDriverWorkloadStats, exportDriverWorkload } from '../api/driver.js'
import { useUserStore } from '../stores/user.js'

const userStore = useUserStore()
const list = ref([])
const workloadStats = ref([])
const dialogVisible = ref(false)
const form = ref({})
const activeTab = ref('list')

const now = new Date()
const defaultMonth = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}`
const filterMonth = ref(defaultMonth)
const filterDriverId = ref(null)

const summary = computed(() => {
  const stats = workloadStats.value || []
  const totalOrders = stats.reduce((sum, s) => sum + (s.completed_orders || 0), 0)
  const totalMileage = stats.reduce((sum, s) => sum + (s.total_mileage || 0), 0)
  const totalFuelAmount = stats.reduce((sum, s) => sum + Number(s.total_fuel_amount || 0), 0)
  const totalFuelCost = stats.reduce((sum, s) => sum + Number(s.total_fuel_cost || 0), 0)
  const avgConsumption = totalMileage > 0 ? (totalFuelAmount / totalMileage * 100).toFixed(2) : '0.00'
  return {
    totalOrders,
    totalMileage,
    totalFuelAmount: totalFuelAmount.toFixed(2),
    totalFuelCost: totalFuelCost.toFixed(2),
    avgConsumption
  }
})

function fmtDate(d) {
  if (!d) return '-'
  return d.split('T')[0]
}

async function load() {
  list.value = await listDrivers()
}

async function loadWorkloadStats() {
  const [year, month] = filterMonth.value.split('-').map(Number)
  const params = { year, month }
  if (filterDriverId.value) {
    params.driver_id = filterDriverId.value
  }
  workloadStats.value = await getDriverWorkloadStats(params)
}

async function handleExport() {
  const [year, month] = filterMonth.value.split('-').map(Number)
  const params = { year, month }
  if (filterDriverId.value) {
    params.driver_id = filterDriverId.value
  }
  try {
    const blob = await exportDriverWorkload(params)
    const url = window.URL.createObjectURL(new Blob([blob], { type: 'text/csv;charset=utf-8-sig' }))
    const link = document.createElement('a')
    link.href = url
    link.download = `driver_workload_${year}_${month}.csv`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
    ElMessage.success('导出成功')
  } catch (e) {
    ElMessage.error('导出失败')
  }
}

function openDialog(row = null) {
  form.value = row ? { ...row } : {}
  dialogVisible.value = true
}

async function submit() {
  const data = { ...form.value }
  if (data.id) {
    await updateDriver(data.id, data)
  } else {
    await createDriver(data)
  }
  dialogVisible.value = false
  await load()
}

async function remove(id) {
  await ElMessageBox.confirm('确认禁用该司机？', '提示', { type: 'warning' })
  await deleteDriver(id)
  await load()
}

onMounted(async () => {
  await load()
  await loadWorkloadStats()
})
</script>

<style scoped>
.toolbar { margin-bottom: 12px; }
.summary-row { margin-bottom: 16px; }
.summary-card { text-align: center; }
.summary-value { font-size: 22px; font-weight: 700; color: #409eff; }
.summary-label { font-size: 13px; color: #666; margin-top: 6px; }
</style>
