/**
 * Smart Search with auto-suggest
 * Debounced keyword search calling /api/search
 */
(function () {
    const searchInput = document.getElementById('searchInput');
    const searchResults = document.getElementById('searchResults');
    if (!searchInput || !searchResults) return;

    let debounceTimer = null;

    searchInput.addEventListener('input', function () {
        const query = this.value.trim();

        clearTimeout(debounceTimer);

        if (query.length < 2) {
            searchResults.classList.remove('active');
            searchResults.innerHTML = '';
            return;
        }

        debounceTimer = setTimeout(async () => {
            try {
                const res = await fetch(`/api/search?q=${encodeURIComponent(query)}`);
                const data = await res.json();

                if (data.length === 0) {
                    searchResults.innerHTML = `
                        <div class="search-no-results">
                            <i class="bi bi-search"></i> No results for "${query}"
                        </div>`;
                    searchResults.classList.add('active');
                    return;
                }

                let html = '';
                data.forEach(item => {
                    html += `
                        <a href="/product/${item.id}" class="search-result-item" style="text-decoration: none; color: inherit;">
                            ${item.image_url
                                ? `<img src="${item.image_url}" alt="${item.name}" onerror="this.style.display='none'">`
                                : '<div style="width:45px;height:45px;background:var(--bg-card);border-radius:8px;display:flex;align-items:center;justify-content:center;"><i class="bi bi-bag"></i></div>'
                            }
                            <div class="search-result-info">
                                <h6>${highlightMatch(item.name, query)}</h6>
                                <small>${item.category} · ₹${item.price} · ⭐ ${item.rating}</small>
                            </div>
                        </a>`;
                });

                searchResults.innerHTML = html;
                searchResults.classList.add('active');
            } catch (err) {
                console.error('Search error:', err);
            }
        }, 300);
    });

    // Highlight matching text
    function highlightMatch(text, query) {
        const regex = new RegExp(`(${query})`, 'gi');
        return text.replace(regex, '<mark style="background: rgba(124,58,237,0.3); color: var(--text-primary); padding: 0 2px; border-radius: 2px;">$1</mark>');
    }

    // Close results on click outside
    document.addEventListener('click', function (e) {
        if (!e.target.closest('#searchContainer')) {
            searchResults.classList.remove('active');
        }
    });

    // Navigate with keyboard
    searchInput.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') {
            searchResults.classList.remove('active');
            searchInput.blur();
        }
    });
})();
