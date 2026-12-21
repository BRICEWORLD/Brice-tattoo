const menuButton = document.querySelector('.menu-toggle');
const nav = document.querySelector('.main-nav');
menuButton?.addEventListener('click', () => {
  const isOpen = nav.classList.toggle('open');
  menuButton.setAttribute('aria-expanded', String(isOpen));
});
nav?.querySelectorAll('a').forEach(link => link.addEventListener('click', () => {
  nav.classList.remove('open');
  menuButton?.setAttribute('aria-expanded', 'false');
}));

let activeFilter = 'all';
const cards = [...document.querySelectorAll('.tattoo-card')];
const searchInput = document.getElementById('searchInput');
const emptyState = document.getElementById('emptyState');

function updateGallery() {
  const term = (searchInput?.value || '').trim().toLocaleLowerCase('fa');
  let visible = 0;
  cards.forEach(card => {
    const matchesCategory = activeFilter === 'all' || card.dataset.category === activeFilter;
    const searchable = (card.dataset.search + ' ' + card.innerText).toLocaleLowerCase('fa');
    const matchesSearch = !term || searchable.includes(term);
    const show = matchesCategory && matchesSearch;
    card.hidden = !show;
    if (show) visible++;
  });
  emptyState.hidden = visible !== 0;
}

document.querySelectorAll('.filter').forEach(button => {
  button.addEventListener('click', () => {
    document.querySelector('.filter.active')?.classList.remove('active');
    button.classList.add('active');
    activeFilter = button.dataset.filter;
    updateGallery();
  });
});
document.querySelectorAll('[data-filter-link]').forEach(link => {
  link.addEventListener('click', () => {
    activeFilter = link.dataset.filterLink;
    document.querySelectorAll('.filter').forEach(button => {
      button.classList.toggle('active', button.dataset.filter === activeFilter);
    });
    updateGallery();
  });
});
searchInput?.addEventListener('input', updateGallery);
