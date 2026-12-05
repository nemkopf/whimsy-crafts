import { createContext, useContext, useEffect, useReducer } from 'react'
import { track } from '../analytics'

const CartContext = createContext()

// The cart is kept in the browser so it survives a reload and a trip to Stripe checkout and back
const STORAGE_KEY = 'wc_cart_jewelry'

function loadCart() {
  try {
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY))
    return Array.isArray(saved) ? saved.filter(i => i && i.id && i.quantity > 0) : []
  } catch {
    return []
  }
}

function cartReducer(state, action) {
  switch (action.type) {
    case 'ADD_ITEM': {
      const existing = state.find(item =>
        item.id === action.item.id &&
        item.size === action.item.size &&
        item.color === action.item.color
      )
      if (existing) {
        return state.map(item =>
          item === existing ? { ...item, quantity: item.quantity + 1 } : item
        )
      }
      return [...state, { ...action.item, quantity: 1 }]
    }
    case 'REMOVE_ITEM':
      return state.filter((_, index) => index !== action.index)
    case 'UPDATE_QUANTITY':
      return state
        .map((item, index) =>
          index === action.index ? { ...item, quantity: action.quantity } : item
        )
        .filter(item => item.quantity > 0)
    case 'CLEAR_CART':
      return []
    default:
      return state
  }
}

export function CartProvider({ children }) {
  const [cart, dispatch] = useReducer(cartReducer, undefined, loadCart)

  useEffect(() => {
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(cart)) } catch { /* private mode / storage full */ }
  }, [cart])

  const addItem = (item) => dispatch({ type: 'ADD_ITEM', item })
  const removeItem = (index) => {
    track('remove_from_cart', { id: cart[index]?.id, name: cart[index]?.name })
    dispatch({ type: 'REMOVE_ITEM', index })
  }
  const updateQuantity = (index, quantity) => {
    track('change_quantity', { id: cart[index]?.id, from: cart[index]?.quantity, to: quantity })
    dispatch({ type: 'UPDATE_QUANTITY', index, quantity })
  }
  const clearCart = () => dispatch({ type: 'CLEAR_CART' })

  const totalItems = cart.reduce((sum, item) => sum + item.quantity, 0)
  const totalPrice = cart.reduce((sum, item) => sum + item.price * item.quantity, 0)

  return (
    <CartContext.Provider value={{ cart, addItem, removeItem, updateQuantity, clearCart, totalItems, totalPrice }}>
      {children}
    </CartContext.Provider>
  )
}

export function useCart() {
  return useContext(CartContext)
}
