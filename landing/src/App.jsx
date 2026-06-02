import Header from './components/Header'
import ShopCard from './components/ShopCard'
import About from './components/About'
import Contact from './components/Contact'
import Footer from './components/Footer'
import styles from './App.module.css'

function App() {
  const shops = [
    {
      name: 'Knits',
      description: 'Handknitted socks, hats, gloves and more. Made with love from quality wool.',
      url: 'https://knits.whimsy-crafts.com',
      available: true,
      icon: '🧶'
    }
  ]

  return (
    <div>
      <Header />
      <main>
        <section className={styles.shopsSection}>
          <h2 className={styles.sectionTitle}>Our Shops</h2>
          <p className={styles.sectionSubtitle}>Each shop is a little world of its own</p>
          <div className={styles.shopsGrid}>
            {shops.map(shop => (
              <ShopCard key={shop.name} shop={shop} />
            ))}
          </div>
        </section>
        <About />
        <Contact />
      </main>
      <Footer />
    </div>
  )
}

export default App
