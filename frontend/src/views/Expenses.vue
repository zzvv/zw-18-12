<template>
  <div>
    <div class="toolbar">
      <el-button type="primary" @click="openDialog()">新增费用</el-button>
      <el-select v-model="filterType" placeholder="费用类型" clearable style="width: 140px; margin-left: 12px;">
        <el-option label="加油" value="加油" />
        <el-option label="维修" value="维修" />
        <el-option label="保险" value="保险" />
        <el-option label="过路费" value="过路费" />
        <el-option label="停车费" value="停车费" />
        <el-option label="其他" value="其他" />
      </el-select>
    </div>
    <el-table :data="filteredList" size="small" border>
      <el-table-column prop="vehicle" label="车辆" width="120">
        <template #default="{ row }">{{ row.vehicle?.plate_no || '-' }}</template>
      </el-table-column>
      <el-table-column prop="expense_type" label="费用类型" width="100" />
      <el-table-column prop="amount" label="原价(元)" width="100">
        <template #default="{ row }">¥{{ Number(row.amount).toFixed(2) }}</template>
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
      <el-table-column prop="date" label="日期" width="110">
        <template #default="{ row }">{{ fmtDate(row.date) }}</template>
      </el-table-column>
      <el-table-column prop="mileage" label="里程" width="100" />
      <el-table-column prop="remark" label="备注" />
    </el-table>

    <el-dialog v-model="dialogVisible" title="新增费用" width="520px">
      <el-form :model="form" label-width="100px" :rules="formRules" ref="formRef">
        <el-form-item label="车辆" prop="vehicle_id">
          <el-select v-model="form.vehicle_id" style="width: 100%">
            <el-option v-for="v in vehicles" :key="v.id" :label="v.plate_no" :value="v.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="费用类型" prop="expense_type">
          <el-select v-model="form.expense_type" style="width: 100%">
            <el-option label="加油" value="加油" />
            <el-option label="维修" value="维修" />
            <el-option label="保险" value="保险" />
            <el-option label="过路费" value="过路费" />
            <el-option label="停车费" value="停车费" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>
        <el-form-item label="原价(元)" prop="amount">
          <el-input-number v-model="form.amount" :min="0.01" :max="9999999.99" :precision="2" :controls="false" style="width: 100%" @change="calcPaid" />
        </el-form-item>
        <el-form-item label="折扣(元)" prop="discount">
          <el-input-number v-model="form.discount" :min="0" :max="maxDiscount" :precision="2" :controls="false" style="width: 100%" @change="calcPaid" />
          <div class="form-tip" v-if="form.amount > 0">折扣不能超过原价 ¥{{ form.amount }}</div>
        </el-form-item>
        <el-form-item label="实付(元)">
          <div class="paid-amount-display">¥ {{ paidAmount.toFixed(2) }}</div>
          <div class="form-tip">实付 = 原价 - 折扣，由系统自动计算</div>
        </el-form-item>
        <el-form-item label="日期">
          <el-date-picker v-model="form.date" type="date" value-format="YYYY-MM-DDTHH:mm:ss" style="width: 100%" />
        </el-form-item>
        <el-form-item label="里程" prop="mileage">
          <el-input-number v-model="form.mileage" :min="0" :max="9999999" :controls="false" style="width: 100%" />
        </el-form-item>
        <el-form-item label="备注"><el-input v-model="form.remark" type="textarea" :rows="2" /></el-form-item>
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
import { listExpenses, createExpense } from '../api/expense.js'
import { listVehicles } from '../api/vehicle.js'

const list = ref([])
const vehicles = ref([])
const filterType = ref('')
const dialogVisible = ref(false)
const form = ref({})
const formRef = ref(null)

const formRules = {
  vehicle_id: [{ required: true, message: '请选择车辆', trigger: 'change' }],
  expense_type: [{ required: true, message: '请选择费用类型', trigger: 'change' }],
  amount: [
    { required: true, message: '请输入金额', trigger: 'blur' },
    { type: 'number', min: 0.01, max: 9999999.99, message: '金额范围0.01~9999999.99', trigger: 'blur' }
  ],
  discount: [
    { type: 'number', min: 0, message: '折扣不能为负数', trigger: 'blur' }
  ],
  mileage: [
    { type: 'number', min: 0, max: 9999999, message: '里程范围0~9999999', trigger: 'blur' }
  ]
}

const maxDiscount = computed(() => {
  return Number(form.value.amount) || 0
})

const paidAmount = computed(() => {
  const amount = Number(form.value.amount) || 0
  const discount = Number(form.value.discount) || 0
  return Math.max(0, amount - discount)
})

const filteredList = computed(() => {
  if (!filterType.value) return list.value
  return list.value.filter(e => e.expense_type === filterType.value)
})

function calcPaid() {
  if (Number(form.value.discount) > maxDiscount.value) {
    ElMessage.warning(`折扣不能超过原价 ¥${maxDiscount.value}`)
    form.value.discount = maxDiscount.value
  }
}

function fmtDate(d) {
  if (!d) return '-'
  return d.split('T')[0]
}

async function load() {
  list.value = await listExpenses()
  vehicles.value = await listVehicles()
}

function openDialog() {
  form.value = { amount: 0, discount: 0, mileage: 0 }
  dialogVisible.value = true
}

async function submit() {
  if (!formRef.value) return
  await formRef.value.validate()
  const amount = Number(form.value.amount)
  const discount = Number(form.value.discount)
  if (discount > amount) {
    ElMessage.error(`折扣金额(¥${discount})不能超过原价(¥${amount})`)
    return
  }
  await createExpense({
    ...form.value,
    amount: amount,
    discount: discount
  })
  dialogVisible.value = false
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
