import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', component: () => import('../App.vue'), redirect: '/contacts' },
  {
    path: '/contacts',
    component: () => import('../App.vue'),
    children: [{ path: '', component: () => import('../components/Contacts.vue') }]
  },
  {
    path: '/settings',
    component: () => import('../App.vue'),
    children: [{ path: '', component: () => import('../components/Settings.vue') }]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
