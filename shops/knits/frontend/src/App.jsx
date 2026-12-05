import { useEffect } from 'react'
import { BrowserRouter, Routes, Route, Outlet, useLocation } from 'react-router-dom'
import { trackPageView } from './analytics'
import { CartProvider } from './context/CartContext'
import { AdminProvider } from './context/AdminContext'
import Header from './components/Header'
import Footer from './components/Footer'
import HomePage from './pages/HomePage'
import ProductPage from './pages/ProductPage'
import CartPage from './pages/CartPage'
import OrderSuccess from './pages/OrderSuccess'
import AdminLogin from './pages/AdminLogin'
import AdminProducts from './pages/AdminProducts'
import AdminProductEdit from './pages/AdminProductEdit'

/** Layout wrapper for the public shop (adds header + footer). */
function ShopLayout() {
  const location = useLocation()
  useEffect(() => { trackPageView() }, [location])

  return (
    <>
      <Header />
      <Outlet />
      <Footer />
    </>
  )
}

function App() {
  return (
    <AdminProvider>
      <CartProvider>
        <BrowserRouter>
          <Routes>
            {/* Admin pages — no shop chrome */}
            <Route path="/admin/login"       element={<AdminLogin />} />
            <Route path="/admin/products"    element={<AdminProducts />} />
            <Route path="/admin/product/:id" element={<AdminProductEdit />} />

            {/* Public shop — wrapped in Header/Footer */}
            <Route element={<ShopLayout />}>
              <Route path="/"            element={<HomePage />} />
              <Route path="/product/:id" element={<ProductPage />} />
              <Route path="/cart"           element={<CartPage />} />
              <Route path="/order/success" element={<OrderSuccess />} />
            </Route>
          </Routes>
        </BrowserRouter>
      </CartProvider>
    </AdminProvider>
  )
}

export default App
