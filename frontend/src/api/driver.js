import request from './request.js'

export function listDrivers() {
  return request.get('/drivers')
}

export function createDriver(data) {
  return request.post('/drivers', data)
}

export function updateDriver(id, data) {
  return request.put(`/drivers/${id}`, data)
}

export function deleteDriver(id) {
  return request.delete(`/drivers/${id}`)
}

export function getDriverWorkloadStats(params) {
  return request.get('/drivers/workload/stats', { params })
}

export function exportDriverWorkload(params) {
  return request.get('/drivers/workload/export', { 
    params, 
    responseType: 'blob' 
  })
}
