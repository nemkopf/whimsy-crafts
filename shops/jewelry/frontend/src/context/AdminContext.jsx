import { createContext, useContext, useState } from 'react'

const AdminContext = createContext(null)

export function AdminProvider({ children }) {
  const [token, setToken] = useState(() => sessionStorage.getItem('adminToken') || '')

  function login(t) {
    sessionStorage.setItem('adminToken', t)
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
