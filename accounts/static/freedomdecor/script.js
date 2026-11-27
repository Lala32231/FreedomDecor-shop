/* Додавання в кошик без перезавантаження сторінки */
document.addEventListener('submit', async event => {
  const form = event.target.closest('.add-form');
  if (!form) return;

  event.preventDefault();
  const button = form.querySelector('button');

  try {
    const response = await fetch(form.action, {
      method: 'POST',
      body: new FormData(form),
      headers: { 'X-Requested-With': 'XMLHttpRequest' },
    });
    const data = await response.json();

    document.getElementById('cart-count').textContent = data.count;
    button.textContent = 'Додано';
    setTimeout(() => { button.textContent = 'У кошик'; }, 1200);
  } catch (error) {
    form.submit();   // якщо щось пішло не так, відправляємо форму звичайним способом
  }
});
