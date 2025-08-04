document.getElementById('search-form').addEventListener('submit', async (e) => {
  e.preventDefault();

  const source = document.getElementById('source').value;
  const destination = document.getElementById('destination').value;
  const date = document.getElementById('date').value;

  const resultsDiv = document.getElementById('results');
  resultsDiv.innerHTML = 'Loading...';

  try {
    const response = await fetch(`/api/search_trains?source=${source}&destination=${destination}&date=${date}`);
    const data = await response.json();

    if (!data.trains || data.trains.length === 0) {
      resultsDiv.innerHTML = '<p>No trains found for the selected date.</p>';
      return;
    }

    resultsDiv.innerHTML = '';
    data.trains.forEach(train => {
      const card = document.createElement('div');
      card.className = 'train-card';
      card.innerHTML = `
        <div class="train-header">
          <span class="train-num">${train.number}</span>
          <span class="train-name">${train.name}</span>
        </div>
        <div class="train-details">
          ${train.source} <span class="arrow-symbol">→</span> ${train.destination}
        </div>
        <div class="train-meta">
          Departure: ${train.departure}<br>
          Arrival: ${train.arrival}<br>
          Duration: <span class="train-duration">${train.duration}</span>
        </div>
        <button class="book-btn" onclick="bookTrain('${train.id}', this)">Book</button>
      `;
      resultsDiv.appendChild(card);
    });
  } catch (error) {
    resultsDiv.innerHTML = '<p>Error fetching train data.</p>';
  }
});

async function bookTrain(trainId, button) {
  button.disabled = true;
  button.textContent = 'Booking...';

  try {
    const response = await fetch(`/api/book_train/${trainId}`, {
      method: 'POST'
    });
    const data = await response.json();
    button.textContent = data.message;
    button.classList.add('booked');
  } catch {
    button.textContent = 'Booking Failed';
    button.classList.add('booking-failed');
  }
}
