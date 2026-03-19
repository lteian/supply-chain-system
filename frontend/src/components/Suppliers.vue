<template>
  <div class="suppliers-page">
    <div class="page-header">
      <h1>供应商管理</h1>
      <div class="header-actions">
        <el-button type="success" @click="handleExport">
          <el-icon><Download /></el-icon> 导出数据
        </el-button>
        <el-button type="primary" @click="showAddDialog" v-if="isAdmin">
          <el-icon><Plus /></el-icon> 新增供应商
        </el-button>
      </div>
    </div>

    <!-- Search -->
    <el-card class="search-card">
      <el-form :inline="true">
        <el-form-item label="搜索">
          <el-input v-model="searchQuery" placeholder="名称/分类/备注" clearable @keyup.enter="loadSuppliers" />
        </el-form-item>
        <el-form-item label="类型">
          <el-select v-model="searchType" placeholder="全部" clearable @change="loadSuppliers">
            <el-option label="软件厂商" value="软件厂商" />
            <el-option label="硬件供应商" value="硬件供应商" />
            <el-option label="维保服务商" value="维保服务商" />
            <el-option label="安全审计" value="安全审计" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadSuppliers">搜索</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- Table -->
    <el-table :data="suppliers" style="width: 100%" border stripe>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="name" label="供应商名称" min-width="200" />
      <el-table-column prop="type" label="类型" width="120" />
      <el-table-column prop="category" label="服务分类" width="150" />
      <el-table-column label="合同期限" width="220">
        <template #default="{ row }">
          {{ row.contract_start || '-' }} 至 {{ row.contract_end || '-' }}
        </template>
      </el-table-column>
      <el-table-column prop="is_active" label="状态" width="80">
        <template #default="{ row }">
          <el-tag :type="row.is_active ? 'success' : 'danger'">
            {{ row.is_active ? '有效' : '无效' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="contact_count" label="联系人" width="80">
        <template #default="{ row }">
          {{ row.contact_count || 0 }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="220" fixed="right">
        <template #default="{ row }">
          <el-button size="small" @click="viewContacts(row)">联系人</el-button>
          <el-button size="small" @click="viewLogs(row)">
            <el-icon><Document /></el-icon> 变更记录
          </el-button>
          <el-button size="small" type="primary" @click="showEditDialog(row)" v-if="isAdmin">
            <el-icon><Edit /></el-icon> 编辑
          </el-button>
          <el-button size="small" type="danger" @click="handleDelete(row)" v-if="isAdmin">
            <el-icon><Delete /></el-icon> 删除
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- Add/Edit Dialog -->
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="500px">
      <el-form :model="form" ref="formRef" label-width="120px">
        <el-form-item label="供应商名称" required>
          <el-input v-model="form.name" placeholder="请输入供应商名称" />
        </el-form-item>
        <el-form-item label="类型">
          <el-select v-model="form.type" placeholder="请选择类型">
            <el-option label="软件厂商" value="软件厂商" />
            <el-option label="硬件供应商" value="硬件供应商" />
            <el-option label="维保服务商" value="维保服务商" />
            <el-option label="安全审计" value="安全审计" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>
        <el-form-item label="服务分类">
          <el-input v-model="form.category" placeholder="例如：网络设备" />
        </el-form-item>
        <el-form-item label="合同开始日期">
          <el-date-picker v-model="form.contract_start" type="date" placeholder="选择日期" style="width: 100%" />
        </el-form-item>
        <el-form-item label="合同结束日期">
          <el-date-picker v-model="form.contract_end" type="date" placeholder="选择日期" style="width: 100%" />
        </el-form-item>
        <el-form-item label="服务级别协议 (SLA)">
          <el-input v-model="form.sla" type="textarea" rows="2" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.remarks" type="textarea" rows="3" />
        </el-form-item>
        <el-form-item label="状态">
          <el-switch v-model="form.is_active" active-text="有效" inactive-text="无效" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">保存</el-button>
      </template>
    </el-dialog>

    <!-- Logs Dialog -->
    <el-dialog v-model="logsDialogVisible" title="变更记录" width="700px">
      <el-table :data="currentLogs" style="width: 100%" max-height="400" size="small">
        <el-table-column prop="created_at" label="变更时间" width="180" />
        <el-table-column prop="reason" label="变更原因" width="200" :ellipsis="true" />
        <el-table-column prop="old_value" label="原值" width="200" :ellipsis="true" />
        <el-table-column prop="new_value" label="新值" width="200" :ellipsis="true" />
        <el-table-column prop="change_type" label="类型" width="80">
          <template #default="{ row }">
            <el-tag :type="getChangeType(row.change_type)">{{ getChangeText(row.change_type) }}</el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'
import { ElMessage, ElMessageBox } from 'element-plus'

const router = useRouter()
const suppliers = ref([])
const searchQuery = ref('')
const searchType = ref('')
const dialogVisible = ref(false)
const dialogTitle = ref('新增供应商')
const logsDialogVisible = ref(false)
const currentLogs = ref([])
const editingItem = ref(null)

const form = ref({
  name: '',
  type: '软件厂商',
  category: '',
  contract_start: null,
  contract_end: null,
  sla: '',
  remarks: '',
  is_active: true
})

const formRef = ref(null)
const isAdmin = computed(() => JSON.parse(localStorage.getItem('user') || '{}').role === 'admin')

const api = axios.create({ baseURL: '/api' })
api.interceptors.request.use((config) => {
  config.headers.Authorization = `Bearer ${localStorage.getItem('token')}`
  return config
})

onMounted(() => loadSuppliers())

const loadSuppliers = async () => {
  try {
    const params = { skip: 0, limit: 100 }
    if (searchQuery.value) params.search = searchQuery.value
    if (searchType.value) params.supplier_type = searchType.value
    
    const res = await api.get('/suppliers', { params })
    suppliers.value = res.data
  } catch (error) {
    ElMessage.error('加载供应商列表失败')
    console.error(error)
  }
}

const showAddDialog = () => {
  dialogTitle.value = '新增供应商'
  editingItem.value = null
  form.value = { name: '', type: '软件厂商', category: '', contract_start: null, contract_end: null, sla: '', remarks: '', is_active: true }
  dialogVisible.value = true
}

const showEditDialog = (item) => {
  dialogTitle.value = '编辑供应商'
  editingItem.value = item
  form.value = { ...item }
  dialogVisible.value = true
}

const handleSubmit = async () => {
  if (!form.value.name) { ElMessage.warning('请输入供应商名称'); return }
  
  try {
    if (editingItem.value) {
      await api.put(`/suppliers/${editingItem.value.id}`, form.value)
      ElMessage.success('更新成功')
    } else {
      await api.post('/suppliers', form.value)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    await loadSuppliers()
  } catch (error) {
    ElMessage.error('操作失败')
    console.error(error)
  }
}

const handleDelete = async (item) => {
  try {
    await ElMessageBox.confirm(`确定删除 "${item.name}" 吗？`, '警告', { type: 'warning' })
    await api.delete(`/suppliers/${item.id}`)
    ElMessage.success('删除成功')
    await loadSuppliers()
  } catch (error) {
    if (error !== 'cancel') ElMessage.error('删除失败')
  }
}

const viewContacts = (item) => {
  router.push(`/contacts?supplier_id=${item.id}`)
}

const viewLogs = async (item) => {
  try {
    const res = await api.get(`/logs/suppliers/${item.id}`)
    currentLogs.value = res.data
    logsDialogVisible.value = true
  } catch (error) {
    ElMessage.error('加载变更记录失败')
  }
}

const handleExport = async () => {
  try {
    const res = await api.get('/export/suppliers', { responseType: 'blob' })
    const url = window.URL.createObjectURL(new Blob([res.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', 'suppliers.csv')
    document.body.appendChild(link)
    link.click()
    link.remove()
  } catch (error) {
    ElMessage.error('导出失败')
  }
}

const getChangeType = (type) => {
  const map = { create: 'success', update: 'warning', delete: 'danger' }
  return map[type] || ''
}

const getChangeText = (type) => {
  const map = { create: '创建', update: '更新', delete: '删除' }
  return map[type] || type
}
</script>

<style scoped>
.suppliers-page { padding: 20px; }
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.page-header h1 { margin: 0; }
.header-actions { display: flex; gap: 10px; }
.search-card { margin-bottom: 20px; }
</style>
