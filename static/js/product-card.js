const money = (amount) => new Intl.NumberFormat('en-IN', {
  style: 'currency', currency: 'INR', maximumFractionDigits: 0,
}).format(amount);

export function productCard(product, index) {
  const flavor = index === 1 ? 'HAZELNUT' : 'CLASSIC';
  const artClass = index === 1 ? 'art-hazelnut' : 'art-classic';
  const column = document.createElement('div');
  column.className = 'col-12 col-xl-6';
  column.innerHTML = `
    <article class="product-card card h-100">
      <div class="row g-0 h-100">
        <div class="col-12 col-md-5">
          <div class="product-art ${artClass}">
            <span class="product-badge">${product.badge}</span>
            <div class="product-halo"></div>
            <div class="mini-can"><span>DAILY</span><b>BREW</b><small>${flavor} COLD COFFEE</small></div>
            <span class="pack-note">6 × 200 ml</span>
          </div>
        </div>
        <div class="col-12 col-md-7">
          <div class="product-info d-flex h-100 flex-column">
            <div class="product-rating"><span aria-label="Rated ${product.rating} out of 5">★★★★★</span><small>${product.rating} (${product.reviewCount} reviews)</small></div>
            <h3>${product.name}</h3>
            <p class="product-subtitle">${product.subtitle}</p>
            <div class="product-benefits">${product.benefits.map((benefit) => `<span>✓ &nbsp;${benefit}</span>`).join('')}</div>
            <div class="product-purchase mt-auto">
              <div><strong>${money(product.price)}</strong><del>${money(product.mrp)}</del><small>${product.size}</small></div>
              <button class="btn btn-forest add-button" type="button" data-product="${product.id}">Add to bag <span aria-hidden="true">＋</span></button>
            </div>
            <div class="product-details-list">
              <details class="product-details"><summary>Ingredients &amp; how to serve</summary><div class="details-content"><div class="details-content-inner"><p><b>Ingredients:</b> ${product.ingredients}</p><p>${product.serving}</p></div></div></details>
              <details class="product-details"><summary>Questions about this brew</summary><div class="details-content"><div class="details-content-inner">${product.faqs.map((faq) => `<p><b>${faq.question}</b> ${faq.answer}</p>`).join('')}</div></div></details>
            </div>
          </div>
        </div>
      </div>
    </article>`;
  return column;
}
