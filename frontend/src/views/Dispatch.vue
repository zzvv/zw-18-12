<template>
  <div>
    <div class="toolbar">
      <el-button type="primary" @click="openCreate()">新增调度</el-button>
      <el-select v-model="filterStatus" placeholder="状态筛选" clearable style="width: 140px; margin-left: 12px;">
        <el-option label="待派车" value="pending" />
        <el-option label="已派车" value="assigned" />
        <el-option label="进行中" value="in_progress" />
        <el-option label="已完成" value="completed" />
      </el-select>
    </div>
    <el-table :data="filteredList" size="small" border>
      <el-table-column prop="order_no" label="调度单号" width="170" />
      <el-table-column prop="destination" label="目的地" />
      <el-table-column prop="purpose" label="用途" />
      <el-table-column prop="applicant_name" label="申请人" width="100" />
      <el-table-column prop="applicant_dept" label="申请部门" width="120" />
      <el-table-column prop="status" label="状态" width="90">
        <template #default="{ row }">
          <el-tag :type="statusType(row.status)" size="small">{{ statusText(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="vehicle" label="车辆" width="120">
        <template #default="{ row }">{{ row.vehicle?.plate_no || '-' }}</template>
      </el-table-column>
      <el-table-column prop="driver" label="司机" width="100">
        <template #default="{ row }">{{ row.driver?.name || '-' }}</template>
      </el-table-column>
      <el-table-column label="操作" width="220">
        <template #default="{ row }">
          <el-button v-if="row.status === 'pending'" size="small" text type="primary" @click="openAssign(row)">派车</el-button>
          <el-button v-if="row.status === 'assigned'" size="small" text type="primary" @click="openStart(row)">出车</el-button>
          <el-button v-if="row.status === 'in_progress'" size="small" text type="success" @click="openComplete(row)">还车</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="createVisible" title="新增调度单" width="520px">
      <el-form :model="createForm" label-width="100px">
        <el-form-item label="目的地"><el-input v-model="createForm.destination" /></el-form-item>
        <el-form-item label="用途"><el-input v-model="createForm.purpose" /></el-form-item>
        <el-form-item label="申请人"><el-input v-model="createForm.applicant_name" /></el-form-item>
        <el-form-item label="申请部门"><el-input v-model="createForm.applicant_dept" /></el-form-item>
        <el-form-item label="计划开始">
          <el-date-picker v-model="createForm.planned_start" type="datetime" value-format="YYYY-MM-DDTHH:mm:ss" style="width: 100%" />
        </el-form-item>
        <el-form-item label="计划结束">
          <el-date-picker v-model="createForm.planned_end" type="datetime" value-format="YYYY-MM-DDTHH:mm:ss" style="width: 100%" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createVisible = false">取消</el-button>
        <el-button type="primary" @click="submitCreate">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="assignVisible" title="派车" width="440px">
      <el-form :model="assignForm" label-width="80px">
        <el-form-item label="车辆">
          <el-select v-model="assignForm.vehicle_id" style="width: 100%">
            <el-option v-for="v in availableVehicles" :key="v.id" :label="v.plate_no" :value="v.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="司机">
          <el-select v-model="assignForm.driver_id" style="width: 100%">
            <el-option v-for="d in drivers" :key="d.id" :label="d.name" :value="d.id" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="assignVisible = false">取消</el-button>
        <el-button type="primary" @click="submitAssign">确认</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="startVisible" title="出车确认" width="400px">
      <el-form :model="startForm" label-width="100px" :rules="startRules" ref="startFormRef">
        <el-form-item label="当前里程" prop="start_mileage">
          <el-input-number v-model="startForm.start_mileage" :min="0" :max="9999999" :controls="false" style="width: 100%" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="startVisible = false">取消</el-button>
        <el-button type="primary" @click="submitStart">确认出车</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="completeVisible" title="还车确认" width="520px">
      <el-form :model="completeForm" label-width="110px" :rules="completeRules" ref="completeFormRef">
        <el-form-item label="结束里程" prop="end_mileage">
          <el-input-number v-model="completeForm.end_mileage" :min="0" :max="9999999" :controls="false" style="width: 100%" />
        </el-form-item>
        <el-form-item label="加油量(升)" prop="fuel_amount">
          <el-input-number v-model="completeForm.fuel_amount" :min="0" :max="9999.99" :precision="2" :controls="false" style="width: 100%" />
        </el-form-item>
        <el-form-item label="油费(元)" prop="fuel_cost">
          <el-input-number v-model="completeForm.fuel_cost" :min="0" :max="9999999.99" :precision="2" :controls="false" style="width: 100%" />
        </el-form-item>
        <el-form-item label="过路费(元)" prop="toll_cost">
          <el-input-number v-model="completeForm.toll_cost" :min="0" :max="9999999.99" :precision="2" :controls="false" style="width: 100%" />
        </el-form-item>
        <el-form-item label="停车费(元)" prop="parking_cost">
          <el-input-number v-model="completeForm.parking_cost" :min="0" :max="9999999.99" :precision="2" :controls="false" style="width: 100%" />
        </el-form-item>
        <el-form-item label="费用合计">
          <div class="total-cost-display">¥ {{ totalCost.toFixed(2) }}</div>
        </el-form-item>
        <el-form-item v-if="completeForm.fuel_amount > 0 && tripMileage > 0" label="百公里油耗">
          <div class="total-cost-display">{{ (Number(completeForm.fuel_amount) / tripMileage * 100).toFixed(2) }} 升/百公里</div>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="completeVisible = false">取消</el-button>
        <el-button type="primary" @click="submitComplete">确认还车</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { listDispatch, createDispatch, assignDispatch, startDispatch, completeDispatch } from '../api/dispatch.js'
import { listVehicles } from '../api/vehicle.js'
import { listDrivers } from '../api/driver.js'

const list = ref([])
const availableVehicles = ref([])
const drivers = ref([])
const filterStatus = ref('')

const createVisible = ref(false)
const createForm = ref({})
const assignVisible = ref(false)
const assignForm = ref({})
const currentAssignId = ref(null)
const startVisible = ref(false)
const startForm = ref({})
const currentStartId = ref(null)
const startFormRef = ref(null)
const completeVisible = ref(false)
const completeForm = ref({})
const currentCompleteId = ref(null)
const completeFormRef = ref(null)
const currentStartMileage = ref(0)

const filteredList = computed(() => {
  if (!filterStatus.value) return list.value
  return list.value.filter(d => d.status === filterStatus.value)
})

const totalCost = computed(() => {
  const f = completeForm.value
  return (Number(f.fuel_cost) || 0) + (Number(f.toll_cost) || 0) + (Number(f.parking_cost) || 0)
})

const tripMileage = computed(() => {
  const end = Number(completeForm.value.end_mileage) || 0
  return end > currentStartMileage.value ? end - currentStartMileage.value : 0
})

const startRules = {
  start_mileage: [
    { required: true, message: '请输入里程', trigger: 'blur' },
    { type: 'number', min: 0, max: 9999999, message: '里程范围0~9999999', trigger: 'blur' }
  ]
}

const completeRules = {
  end_mileage: [
    { required: true, message: '请输入结束里程', trigger: 'blur' },
    { type: 'number', min: 0, max: 9999999, message: '里程范围0~9999999', trigger: 'blur' }
  ],
  fuel_amount: [
    { type: 'number', min: 0, max: 9999.99, message: '加油量范围0~9999.99', trigger: 'blur' }
  ],
  fuel_cost: [
    { type: 'number', min: 0, max: 9999999.99, message: '油费范围0~9999999.99', trigger: 'blur' }
  ],
  toll_cost: [
    { type: 'number', min: 0, max: 9999999.99, message: '过路费范围0~9999999.99', trigger: 'blur' }
  ],
  parking_cost: [
    { type: 'number', min: 0, max: 9999999.99, message: '停车费范围0~9999999.99', trigger: 'blur' }
  ]
}

function statusText(s) {
  const map = { pending: '待派车', assigned: '已派车', in_progress: '进行中', completed: '已完成' }
  return map[s] || s
}
function statusType(s) {
  const map = { pending: 'info', assigned: 'warning', in_progress: 'primary', completed: 'success' }
  return map[s] || 'info'
}

async function load() {
  list.value = await listDispatch()
  const vs = await listVehicles()
  availableVehicles.value = vs.filter(v => v.status === 'available')
  drivers.value = await listDrivers()
}

function openCreate() {
  createForm.value = {}
  createVisible.value = true
}
async function submitCreate() {
  await createDispatch(createForm.value)
  createVisible.value = false
  await load()
}

function openAssign(row) {
  currentAssignId.value = row.id
  assignForm.value = {}
  assignVisible.value = true
}
async function submitAssign() {
  await assignDispatch(currentAssignId.value, assignForm.value)
  assignVisible.value = false
  await load()
}

function openStart(row) {
  currentStartId.value = row.id
  startForm.value = { start_mileage: row.vehicle?.current_mileage || 0 }
  startVisible.value = true
}
async function submitStart() {
  if (!startFormRef.value) return
  await startFormRef.value.validate()
  await startDispatch(currentStartId.value, startForm.value)
  startVisible.value = false
  await load()
}

function openComplete(row) {
  currentCompleteId.value = row.id
  currentStartMileage.value = row.start_mileage || 0
  completeForm.value = { end_mileage: null, fuel_amount: 0, fuel_cost: 0, toll_cost: 0, parking_cost: 0 }
  completeVisible.value = true
}
async function submitComplete() {
  if (!completeFormRef.value) return
  await completeFormRef.value.validate()
  const f = completeForm.value
  if (currentStartMileage.value > 0 && Number(f.end_mileage) < currentStartMileage.value) {
    ElMessage.error(`结束里程(${f.end_mileage})不能小于起始里程(${currentStartMileage.value})`)
    return
  }
  await completeDispatch(currentCompleteId.value, {
    end_mileage: Number(f.end_mileage),
    fuel_amount: Number(f.fuel_amount) || 0,
    fuel_cost: Number(f.fuel_cost) || 0,
    toll_cost: Number(f.toll_cost) || 0,
    parking_cost: Number(f.parking_cost) || 0
  })
  completeVisible.value = false
  await load()
}

onMounted(load)
</script>

<style scoped>
.toolbar { margin-bottom: 12px; }
.total-cost-display {
  font-size: 20px;
  font-weight: 700;
  color: #f56c6c;
  line-height: 32px;
}
</style>
