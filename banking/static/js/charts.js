// NexusBank Charts (Chart.js)

function initCharts() {
  const monthlyEl = document.getElementById('monthlyChart');
  const doughnutEl = document.getElementById('doughnutChart');

  const monthlyData = window.MONTHLY_DATA || [];
  const typeData = window.TYPE_DATA || {};

  const chartDefaults = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        labels: {
          color: 'rgba(240,240,255,0.6)',
          font: { family: 'DM Sans', size: 12 },
          boxWidth: 12,
          padding: 16,
        }
      },
      tooltip: {
        backgroundColor: 'rgba(15,15,26,0.95)',
        borderColor: 'rgba(255,255,255,0.08)',
        borderWidth: 1,
        titleColor: '#f0f0ff',
        bodyColor: 'rgba(240,240,255,0.7)',
        padding: 12,
        cornerRadius: 8,
        titleFont: { family: 'Syne', weight: '600' },
        callbacks: {
          label: ctx => ` $${ctx.parsed.y !== undefined ? ctx.parsed.y.toFixed(2) : ctx.parsed.toFixed(2)}`
        }
      }
    }
  };

  if (monthlyEl && monthlyData.length) {
    new Chart(monthlyEl, {
      type: 'bar',
      data: {
        labels: monthlyData.map(d => d.month),
        datasets: [
          {
            label: 'Deposits',
            data: monthlyData.map(d => d.deposits),
            backgroundColor: 'rgba(16,185,129,0.5)',
            borderColor: 'rgba(16,185,129,0.8)',
            borderWidth: 1,
            borderRadius: 6,
          },
          {
            label: 'Withdrawals',
            data: monthlyData.map(d => d.withdrawals),
            backgroundColor: 'rgba(239,68,68,0.4)',
            borderColor: 'rgba(239,68,68,0.7)',
            borderWidth: 1,
            borderRadius: 6,
          }
        ]
      },
      options: {
        ...chartDefaults,
        scales: {
          x: {
            grid: { color: 'rgba(255,255,255,0.04)', drawBorder: false },
            ticks: { color: 'rgba(240,240,255,0.4)', font: { family: 'DM Sans', size: 11 } }
          },
          y: {
            grid: { color: 'rgba(255,255,255,0.04)', drawBorder: false },
            ticks: {
              color: 'rgba(240,240,255,0.4)',
              font: { family: 'DM Sans', size: 11 },
              callback: v => '$' + v.toLocaleString()
            }
          }
        },
        plugins: { ...chartDefaults.plugins }
      }
    });
  }

  if (doughnutEl) {
    const vals = [typeData.deposits || 0, typeData.withdrawals || 0, typeData.transfers || 0];
    const hasData = vals.some(v => v > 0);
    new Chart(doughnutEl, {
      type: 'doughnut',
      data: {
        labels: ['Deposits', 'Withdrawals', 'Transfers'],
        datasets: [{
          data: hasData ? vals : [1, 0, 0],
          backgroundColor: [
            'rgba(16,185,129,0.7)',
            'rgba(239,68,68,0.7)',
            'rgba(99,102,241,0.7)',
          ],
          borderColor: [
            'rgba(16,185,129,0.9)',
            'rgba(239,68,68,0.9)',
            'rgba(99,102,241,0.9)',
          ],
          borderWidth: 2,
          hoverOffset: 6,
        }]
      },
      options: {
        ...chartDefaults,
        cutout: '72%',
        plugins: {
          ...chartDefaults.plugins,
          tooltip: {
            ...chartDefaults.plugins.tooltip,
            callbacks: {
              label: ctx => ` $${ctx.parsed.toFixed(2)}`
            }
          }
        }
      }
    });
  }
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initCharts);
} else {
  initCharts();
}
