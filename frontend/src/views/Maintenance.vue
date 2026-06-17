<template>
  <div>
    <div class="toolbar">
      <el-button type="primary" @click="openDialog()" v-if="userStore.isAdmin || userStore.userInfo?.role === 'dispatcher'">新增维保</el-button>
      <el-select v-model="filterStatus" placeholder="状态筛选" clearable style="width: 140px; margin-left: 12px;">
        <el-option label="计划中" value="scheduled" />
        <el-option label="已完成" value="completed" />
      </el-select>
    </div>
    <el-table :data="filteredList" size="small" border>
      <el-table-column prop="vehicle" label="车辆" width="120">
        <template #default="{ row }">{{ row.vehicle?.plate_no || '-' }}</template>
      </el-table-column>
      <el-table-column prop="maintenance_type" label="维保类型" width="120" />
      <el-table-column prop="scheduled_date" label="计划日期" width="110">
        <template #default="{ row }">{{ fmtDate(row.scheduled_date) }}</template>
      </el-table-column>
      <el-table-column prop="actual_date" label="实际日期" width="110">
        <template #default="{ row }">{{ fmtDate(row.actual_date) }}</template>
      </el-table-column>
      <el-table-column prop="mileage" label="里程" width="100" />
      <el-table-column prop="cost" label="原价(元)" width="100">
        <template #default="{ row }">¥{{ Number(row.cost).toFixed(2) }}</template>
      </el-table-column>
      <el-table-column prop="discount" label="折扣(元)" width="100">
        <template #default="{ row }">
          <span v-if="row.discount > 0" style="color: #67c23a;">-¥{{ Number(row.discount).toFixed(2) }}</span>
          <span v-else>-</span>
        </template>
      </el-table-column>
      <el-table-column prop="paid_amount" label="实付(元)" width="100">
        <template #default="{ row }">
          <span style="font-weight: 700; color: #f56c6c;">¥{{ Number(row.paid_amount).toFixed(2) }}</span>
        </template>
      </el-table-column>
      <el-table-column prop="provider" label="服务商" />
      <el-table-column prop="status" label="状态" width="90">
        <template #default="{ row }">
          <el-tag :type="row.status === 'completed' ? 'success' : 'info'" size="small">{{ row.status === 'completed' ? '已完成' : '计划中' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="140">
        <template #default="{ row }">
          <el-button v-if="row.status === 'scheduled'" size="small" text type="success" @click="complete(row.id)">完成</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" title="新增维保记录" width="560px">
      <el-form :model="form" label-width="100px" :rules="formRules" ref="formRef">
        <el-form-item label="车辆" prop="vehicle_id">
          <el-select v-model="form.vehicle_id" style="width: 100%">
            <el-option v-for="v in vehicles" :key="v.id" :label="v.plate_no" :value="v.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="维保类型" prop="maintenance_type">
          <el-input v-model="form.maintenance_type" />
        </el-form-item>
        <el-form-item label="计划日期">
          <el-date-picker v-model="form.scheduled_date" type="date" value-format="YYYY-MM-DDTHH:mm:ss" style="width: 100%" />
        </el-form-item>
        <el-form-item label="里程" prop="mileage">
          <el-input-number v-model="form.mileage" :min="0" :max="9999999" :controls="false" style="width: 100%" />
        </el-form-item>
        <el-form-item label="预估费用(元)" prop="cost">
          <el-input-number v-model="form.cost" :min="0" :max="9999999.99" :precision="2" :controls="false" style="width: 100%" @change="calcPaid" />
        </el-form-item>
        <el-form-item label="折扣(元)" prop="discount">
          <el-input-number v-model="form.discount" :min="0" :max="maxDiscount" :precision="2" :controls="false" style="width: 100%" @change="calcPaid" />
          <div class="form-tip" v-if="form.cost > 0">折扣不能超过预估费用 ¥{{ form.cost }}</div>
        </el-form-item>
        <el-form-item label="实付(元)">
          <div class="paid-amount-display">¥ {{ paidAmount.toFixed(2) }}</div>
          <div class="form-tip">实付 = 预估费用 - 折扣，由系统自动计算</div>
        </el-form-item>
        <el-form-item label="服务商"><el-input v-model="form.provider" /></el-form-item>
        <el-form-item label="内容"><el-input v-model="form.content" type="textarea" :rows="2" /></el-form-item>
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
import { ElMessage } from 'element-plus'
import { listMaintenance, createMaintenance, completeMaintenance } from '../api/maintenance.js'
import { listVehicles } from '../api/vehicle.js'
import { useUserStore } from '../stores/user.js'

const userStore = useUserStore()
const list = ref([])
const vehicles = ref([])
const filterStatus = ref('')
const dialogVisible = ref(false)
const form = ref({})
const formRef = ref(null)

const formRules = {
  vehicle_id: [{ required: true, message: '请选择车辆', trigger: 'change' }],
  maintenance_type: [{ required: true, message: '请输入维保类型', trigger: 'blur' }],
  cost: [
    { type: 'number', min: 0, max: 9999999.99, message: '费用范围0~9999999.99', trigger: 'blur' }
  ],
  discount: [
    { type: 'number', min: 0, message: '折扣不能为负数', trigger: 'blur' }
  ],
  mileage: [
    { type: 'number', min: 0, max: 9999999, message: '里程范围0~9999999', trigger: 'blur' }
  ]
}

const maxDiscount = computed(() => {
  return Number(form.value.cost) || 0
})

const paidAmount = computed(() => {
  const cost = Number(form.value.cost) || 0
  const discount = Number(form.value.discount) || 0
  return Math.max(0, cost - discount)
})

const filteredList = computed(() => {
  if (!filterStatus.value) return list.value
  return list.value.filter(m => m.status === filterStatus.value)
})

function calcPaid() {
  if (Number(form.value.discount) > maxDiscount.value) {
    ElMessage.warning(`折扣不能超过预估费用 ¥${maxDiscount.value}`)
    form.value.discount = maxDiscount.value
  }
}

function fmtDate(d) {
  if (!d) return '-'
  return d.split('T')[0]
}

async function load() {
  list.value = await listMaintenance()
  vehicles.value = await listVehicles()
}

function openDialog() {
  form.value = { cost: 0, discount: 0, mileage: 0 }
  dialogVisible.value = true
}

async function submit() {
  if (!formRef.value) return
  await formRef.value.validate()
  const cost = Number(form.value.cost)
  const discount = Number(form.value.discount)
  if (discount > cost) {
    ElMessage.error(`折扣金额(¥${discount})不能超过预估费用(¥${cost})`)
    return
  }
  await createMaintenance({
    ...form.value,
    cost: cost,
    discount: discount
  })
  dialogVisible.value = false
  await load()
}

async function complete(id) {
  await completeMaintenance(id)
  ElMessage.success('维保已完成')
  await load()
}

onMounted(load)
</script>

<style scoped>
.toolbar { margin-bottom: 12px; }
.paid-amount-display {
  font-size: 22px;
  font-weight: 700;
  color: #f56c6c;
  line-height: 36px;
}
.form-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}
</style>
