import Header from './components/Header'
import ShopCard from './components/ShopCard'
import About from './components/About'
import Contact from './components/Contact'
import Footer from './components/Footer'
import styles from './App.module.css'

const SHOPS = [
  {
    variant: 'knits',
    icon: '🧶',
    title: 'Whimsy Knits',
    subtitle: 'Fiber Arts & Knitwear',
    description: 'Cozy handknit hats, scarves, mittens, and more — made from soft, high-quality yarns in colors inspired by the natural world.',
    tags: ['Hats', 'Scarves', 'Mittens', 'Handmade'],
    url: 'https://knits.whimsy-crafts.com',
    available: true,
  },
  {
    variant: 'jewelry',
    icon: '💎',
    title: 'Whimsy Jewels',
    subtitle: 'Gemstone Jewelry',
    description: 'Artisan bracelets and earrings featuring genuine gemstones — amethyst, chrysoprase, freshwater pearls, and more. Each piece is one of a kind.',
    tags: ['Bracelets', 'Earrings', 'Gemstones', 'Sterling Silver'],
    url: 'https://jewelry.whimsy-crafts.com',
    available: true,
  },
]

function App() {
  return (
    <div>
      <Header />
      <main>
        <section className={styles.shopsSection}>
          <h2 className={styles.sectionTitle}>Our Shops</h2>
          <p className={styles.sectionSubtitle}>Each shop is a little world of its own</p>
          <div className={styles.shopsGrid}>
            {SHOPS.map(shop => (
              <ShopCard key={shop.variant} shop={shop} />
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
