import { createContext, useContext, useState } from 'react'
import { markFamilyDevice } from '../analytics'

const AdminContext = createContext(null)

export function AdminProvider({ children }) {
  const [token, setToken] = useState(() => sessionStorage.getItem('adminToken') || '')

  function login(t) {
    sessionStorage.setItem('adminToken', t)
    markFamilyDevice() // anyone who logs into the admin is family, not a customer
    setToken(t)
  }

  function logout() {
    sessionStorage.removeItem('adminToken')
    setToken('')
  }

  return (
    <AdminContext.Provider value={{ token, isAdmin: !!token, login, logout }}>
      {children}
    </AdminContext.Provider>
  )
}

export function useAdmin() {
  return useContext(AdminContext)
}
