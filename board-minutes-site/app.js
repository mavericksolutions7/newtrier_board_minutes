/**
 * New Trier Board Minutes Tracker - Main Application
 */

let meetingsData = [];
let filteredMeetings = [];

// Initialize the application
document.addEventListener('DOMContentLoaded', () => {
    loadMeetingsData();
    setupEventListeners();
});

/**
 * Load meetings data from JSON file
 */
async function loadMeetingsData() {
    try {
        const response = await fetch('data/meetings.json');
        const data = await response.json();

        meetingsData = data.meetings || [];
        filteredMeetings = [...meetingsData];

        // Update generation date in footer
        if (data.generated_at) {
            const date = new Date(data.generated_at);
            document.getElementById('generated-date').textContent = date.toLocaleDateString();
        }

        updateStatistics();
        renderMeetings();
    } catch (error) {
        console.error('Error loading meetings data:', error);
        document.getElementById('meetings-container').innerHTML = `
            <div class="no-results">
                <h3>Error Loading Data</h3>
                <p>Could not load meetings data. Please ensure data/meetings.json exists.</p>
            </div>
        `;
    }
}

/**
 * Setup event listeners for filters
 */
function setupEventListeners() {
    document.getElementById('year-filter').addEventListener('change', applyFilters);
    document.getElementById('search-box').addEventListener('input', applyFilters);
    document.getElementById('food-only').addEventListener('change', applyFilters);
    document.getElementById('confidence-slider').addEventListener('input', (e) => {
        document.getElementById('confidence-value').textContent = e.target.value;
        applyFilters();
    });
    document.getElementById('reset-filters').addEventListener('click', resetFilters);
}

/**
 * Apply all active filters to the meetings data
 */
function applyFilters() {
    const yearFilter = document.getElementById('year-filter').value;
    const searchQuery = document.getElementById('search-box').value.toLowerCase();
    const foodOnly = document.getElementById('food-only').checked;
    const minConfidence = parseInt(document.getElementById('confidence-slider').value);

    filteredMeetings = meetingsData.filter(meeting => {
        // Year filter
        if (yearFilter !== 'all') {
            const meetingYear = meeting.date.split('-')[0];
            if (meetingYear !== yearFilter) return false;
        }

        // Search filter
        if (searchQuery) {
            const searchableText = [
                meeting.date,
                ...meeting.summary,
                meeting.food_evidence,
                ...meeting.budget_items.map(b => b.description)
            ].join(' ').toLowerCase();

            if (!searchableText.includes(searchQuery)) return false;
        }

        // Food signals only filter
        if (foodOnly && meeting.food_confidence === 0) {
            return false;
        }

        // Confidence threshold filter
        if (meeting.food_confidence < minConfidence) {
            return false;
        }

        return true;
    });

    updateStatistics();
    renderMeetings();
}

/**
 * Reset all filters to default values
 */
function resetFilters() {
    document.getElementById('year-filter').value = 'all';
    document.getElementById('search-box').value = '';
    document.getElementById('food-only').checked = false;
    document.getElementById('confidence-slider').value = 0;
    document.getElementById('confidence-value').textContent = '0';
    applyFilters();
}

/**
 * Update statistics dashboard
 */
function updateStatistics() {
    const totalMeetings = meetingsData.length;
    const foodSignals = meetingsData.filter(m => m.food_confidence > 0).length;
    const avgConfidence = totalMeetings > 0
        ? Math.round(meetingsData.reduce((sum, m) => sum + m.food_confidence, 0) / totalMeetings)
        : 0;
    const displayedCount = filteredMeetings.length;

    document.getElementById('stat-total').textContent = totalMeetings;
    document.getElementById('stat-food').textContent = foodSignals;
    document.getElementById('stat-avg').textContent = `${avgConfidence}%`;
    document.getElementById('stat-displayed').textContent = displayedCount;
}

/**
 * Render meetings to the DOM
 */
function renderMeetings() {
    const container = document.getElementById('meetings-container');

    if (filteredMeetings.length === 0) {
        container.innerHTML = `
            <div class="no-results">
                <h3>No Meetings Found</h3>
                <p>Try adjusting your filters to see more results.</p>
            </div>
        `;
        return;
    }

    container.innerHTML = filteredMeetings.map(meeting => createMeetingCard(meeting)).join('');
}

/**
 * Create HTML for a single meeting card
 */
function createMeetingCard(meeting) {
    const hasFoodSignal = meeting.food_confidence > 0;
    const confidenceClass = getConfidenceClass(meeting.food_confidence);
    const formattedDate = formatDate(meeting.date);
    const totalBudget = meeting.budget_items.reduce((sum, item) => sum + item.amount, 0);

    return `
        <article class="meeting-card ${hasFoodSignal ? 'has-food-signal' : ''}">
            <div class="meeting-header">
                <div class="meeting-date">${formattedDate}</div>
                <span class="food-confidence ${confidenceClass}">
                    ${meeting.food_confidence}% Food Signal
                </span>
            </div>

            <div class="meeting-body">
                <div class="section-title">Meeting Summary</div>
                <ul class="summary-list">
                    ${meeting.summary.map(item => `<li>${item}</li>`).join('')}
                </ul>

                ${meeting.budget_items.length > 0 ? `
                    <div class="section-title">Budget Items (${formatCurrency(totalBudget)} total)</div>
                    <div class="budget-items">
                        ${meeting.budget_items.slice(0, 5).map(item => `
                            <div class="budget-item">
                                <span class="budget-description">${item.description}</span>
                                <span class="budget-amount">${formatCurrency(item.amount)}</span>
                            </div>
                        `).join('')}
                        ${meeting.budget_items.length > 5 ? `
                            <div style="text-align: center; color: #666; font-size: 0.9rem; margin-top: 0.5rem;">
                                + ${meeting.budget_items.length - 5} more items
                            </div>
                        ` : ''}
                    </div>
                ` : ''}

                ${hasFoodSignal ? `
                    <div class="section-title">Food Service Evidence</div>
                    <div class="food-evidence">
                        ${meeting.food_evidence}
                    </div>
                ` : ''}
            </div>

            <div class="meeting-footer">
                <a href="${meeting.url}" target="_blank" class="view-pdf">
                    View Full Minutes (PDF)
                </a>
            </div>
        </article>
    `;
}

/**
 * Get CSS class based on confidence score
 */
function getConfidenceClass(confidence) {
    if (confidence === 0) return 'none';
    if (confidence < 40) return 'low';
    if (confidence < 70) return 'medium';
    return 'high';
}

/**
 * Format date as Month Day, Year
 */
function formatDate(dateString) {
    const date = new Date(dateString + 'T00:00:00');
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });
}

/**
 * Format number as currency
 */
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD',
        minimumFractionDigits: 0,
        maximumFractionDigits: 0
    }).format(amount);
}
