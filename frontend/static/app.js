document.addEventListener('DOMContentLoaded', () => {
    fetchCompanies();
    fetchSignals();
});

async function fetchCompanies() {
    try {
        const response = await fetch('/api/companies/');
        if (!response.ok) throw new Error('API Error');
        const data = await response.json();
        const tbody = document.querySelector('#companies-table tbody');
        tbody.innerHTML = '';
        data.forEach(company => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>${company.id.toString().padStart(4, '0')}</td>
                <td><strong>${company.name}</strong></td>
                <td>${company.sub_sector || 'PENDING'}</td>
                <td><a href="${company.website}" target="_blank" style="color:var(--text-secondary);text-decoration:none;">${company.website}</a></td>
            `;
            tbody.appendChild(tr);
        });
    } catch (e) {
        console.error('Error fetching companies:', e);
    }
}

async function fetchSignals() {
    try {
        const response = await fetch('/api/signals/');
        if (!response.ok) throw new Error('API Error');
        const data = await response.json();
        const tbody = document.querySelector('#signals-table tbody');
        tbody.innerHTML = '';
        data.forEach(signal => {
            const tr = document.createElement('tr');
            const typeClass = signal.signal_type === 'hiring' ? 'type-hiring' : 'type-funding';
            const date = new Date(signal.created_at).toISOString().split('T')[1].substring(0, 8);
            tr.innerHTML = `
                <td>${date}</td>
                <td>${signal.company_id.toString().padStart(4, '0')}</td>
                <td class="${typeClass}">${signal.signal_type.toUpperCase()}</td>
                <td>${signal.source.toUpperCase()}</td>
                <td>${signal.content}</td>
            `;
            tbody.appendChild(tr);
        });
    } catch (e) {
        console.error('Error fetching signals:', e);
    }
}

setInterval(() => {
    fetchCompanies();
    fetchSignals();
}, 10000);
