// DOUBLE LINE GRAPHIC tEMPERATURE AND HUMITY -------------
// END DOUBLE LINE GRAPHIC -------------

// DONUT GRAPHIC FOR GASES -------------
const ctx = document.getElementById('myChart1');

new Chart(ctx, {
type: 'doughnut',
data: {
  labels: ['Red', 'Blue'],
  datasets: [{
    label: '# of Votes',
    data: [12, 19],
    backgroundColor: [
      'rgba(23, 186, 137)', 
      'rgba(1, 3, 24)' 
      ],
    borderWidth: 0
  }]
},
options: {
  responsive:true,
  plugins: {
      legend: {
        position: 'top',
      },
      title: {
        display: true,
        text: 'Dioxido de Carbono',
        color: 'rgb(255, 255, 255)'
      }
    }
  },
});


const ctx2 = document.getElementById('myChart2');

new Chart(ctx2, {
type: 'doughnut',
data: {
  labels: ['Red', 'Blue'],
  datasets: [{
    label: '# of Votes',
    data: [12, 19],
    backgroundColor: [
      'rgba(1, 3, 24)', 
      'rgba(145, 227, 82)' 
      ],
    borderWidth: 0
  }]
},
options: {
  responsive:true,
  plugins: {
      legend: {
        position: 'top',
      },
      title: {
        display: true,
        text: 'Dioxido de Carbono',
        color: 'rgb(255, 255, 255)'
      }
    }
  },
});
// END DONUT