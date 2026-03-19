<template>
  <div class="contacts-page">
    <div class="page-header">
      <h1>联系人管理</h1>
      <div class="header-actions">
        <el-button type="success" @click="handleExport">
          <el-icon><Download /></el-icon> 导出数据
        </el-button>
        <el-button type="primary" @click="showAddDialog" v-if="isAdmin">
          <el-icon><Plus /></el-icon> 新增联系人
        </el-button>
      </div>
    </div>

    <!-- Search -->
    <el-card class="search-card">
      <el-form :inline="true">
        <el-form-item label="搜索">
          <el-input v-model="searchQuery" placeholder="姓名/职务/手机/邮箱" clearable @keyup.enter="loadContacts" />
        </el-form-item>
        <el-form-item label="供应商">
          <el-select v-model="supplierFilter" placeholder="全部" clearable @change="loadContacts">
            <el-option v-for="s in suppliers" :key="s.id" :label="s.name" :value="s.id" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadContacts">搜索</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- Table -->
    <el-table :data="contacts" style="width: 100%" border stripe>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="name" label="姓名" width="120" />
      <el-table-column prop="supplier_id" label="供应商" width="200" />
      <el-table-column prop="position" label="职务" width="120" />
      <el-table-column prop="phone" label="手机" width="130" />
      <el-table-column prop="fixed_phone" label="固话" width="130" />
      <el-table-column prop="email" label="邮箱" width="200" />
      <el-table-column prop="responsible_scope" label="负责范围" min-width="150" :ellipsis="true" />
      <el-table-column prop="is_primary" label="主要" width="60">
        <template #default="{ row }">
          <el-tag v-if="row.is_primary" type="success">是</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="220" fixed="right">
        <template #default="{ row }">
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
        <el-form-item label="姓名" required>
          <el-input v-model="form.name" placeholder="请输入姓名" />
        </el-form-item>
        <el-form-item label="供应商" required>
          <el-select v-model="form.supplier_id" placeholder="请选择供应商" style="width: 100%">
            <el-option v-for="s in suppliers" :key="s.id" :label="s.name" :value="s.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="职务">
          <el-input v-model="form.position" placeholder="请输入职务" />
        </el-form-item>
        <el-form-item label="手机">
          <el-input v-model="form.phone" placeholder="请输入手机号" />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="form.email" placeholder="请输入邮箱" />
        </el-form-item>
        <el-form-item label="固话">
          <el-input v-model="form.fixed_phone" placeholder="请输入固话" />
        </el-form-item>
        <el-form-item label="负责范围">
          <el-input v-model="form.responsible_scope" type="textarea" rows="2" placeholder="负责的系统/硬件范围" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.remarks" type="textarea" rows="2" />
        </el-form-item>
        <el-form-item label="主要联系人">
          <el-switch v-model="form.is_primary" active-text="是" inactive-text="否" />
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
import { useRouter, useRoute } from 'vue-router'
import axios from 'axios'
import { ElMessage, ElMessageBox } from 'element-plus'

const router = useRouter()
const route = useRoute()
const contacts = ref([])
const suppliers = ref([])
const searchQuery = ref('')
const supplierFilter = ref(route.query.supplier_id ? Number(route.query.supplier_id) : '')
const dialogVisible = ref(false)
const dialogTitle = ref('新增联系人')
const logsDialogVisible = ref(false)
const currentLogs = ref([])
const editingItem = ref(null)

const form = ref({
  name: '',
  supplier_id: null,
  position: '',
  phone: '',
  email: '',
  fixed_phone: '',
  responsible_scope: '',
  is_primary: false,
  remarks: ''
})

const formRef = ref(null)
const isAdmin = computed(() => JSON.parse(localStorage.getItem('user') || '{}').role === 'admin')

const api = axios.create({ baseURL: '/api' })
api.interceptors.request.use((config) => {
  config.headers.Authorization = `Bearer ${localStorage.getItem('token')}`
  return config
})

onMounted(async () => {
  await loadSuppliers()
  await loadContacts()
})

const loadSuppliers = async () => {
  try {
    const res = await api.get('/suppliers', { params: { limit: 1000 } })
    suppliers.value = res.data
  } catch (error) {
    console.error('Load suppliers error:', error)
  }
}

const loadContacts = async () => {
  try {
    const params = { skip: 0, limit: 100 }
    if (searchQuery.value) params.search = searchQuery.value
    if (supplierFilter.value) params.supplier_id = supplierFilter.value
    
    const res = await api.get('/contacts', { params })
    contacts.value = res.data
  } catch (error) {
    ElMessage.error('加载联系人列表失败')
    console.error(error)
  }
}

const showAddDialog = () => {
  dialogTitle.value = '新增联系人'
  editingItem.value = null
  form.value = { name: '', supplier_id: null, position: '', phone: '', email: '', fixed_phone: '', responsible_scope: '', is_primary: false, remarks: '' }
  dialogVisible.value = true
}

const showEditDialog = (item) => {
  dialogTitle.value = '编辑联系人'
  editingItem.value = item
  form.value = { ...item }
  dialogVisible.value = true
}

const handleSubmit = async () => {
  if (!form.value.name || !form.value.supplier_id) {
    ElMessage.warning('请输入姓名和供应商')
    return
  }
  
  try {
    if (editingItem.value) {
      await api.put(`/contacts/${editingItem.value.id}`, form.value)
      ElMessage.success('更新成功')
    } else {
      await api.post('/contacts', form.value)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    await loadContacts()
  } catch (error) {
    ElMessage.error('操作失败')
    console.error(error)
  }
}

const handleDelete = async (item) => {
  try {
    await ElMessageBox.confirm(`确定删除 "${item.name}" 吗？`, '警告', { type: 'warning' })
    await api.delete(`/contacts/${item.id}`)
    ElMessage.success('删除成功')
    await loadContacts()
  } catch (error) {
    if (error !== 'cancel') ElMessage.error('删除失败')
  }
}

const viewLogs = async (item) => {
  try {
    const res = await api.get(`/logs/contacts/${item.id}`)
    currentLogs.value = res.data
    logsDialogVisible.value = true
  } catch (error) {
    ElMessage.error('加载变更记录失败')
  }
}

const handleExport = async () => {
  try {
    const res = await api.get('/export/contacts', { responseType: 'blob' })
    const url = window.URL.createObjectURL(new Blob([res.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', 'contacts.csv')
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
.contacts-page { padding: 20px; }
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.page-header h1 { margin: 0; }
.header-actions { display: flex; gap: 10px; }
.search-card { margin-bottom: 20px; }
</style>
