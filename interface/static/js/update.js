var myChart;
function updateInterface(){
    $.get(index, function(data){
        console.log(data);  
        if(data) {
            var temperature = $('#temp');
            temperature.empty();
            if(data.temp_now !== undefined) {
                temperature.append('<p class="card-text"><span id="temp">' + data.temp_now + '</span></p>');
            } else {
                temperature.append('<p class="card-text"><span id="temp">0</span></p>');
            }

            var humidity = $('#hum');
            humidity.empty();
            if(data.hum_now !== undefined) {
                humidity.append('<p class="card-text"><span id="hum">' + data.hum_now + '</span></p>');
            } else {
                humidity.append('<p class="card-text"><span id="hum">0</span></p>');
            }

           

            // Actualizar gráfica
            if (myChart) {
                var now = new Date();
                var timeLabel = now.getHours() + ':' + (now.getMinutes()<10?'0':'') + now.getMinutes();

                if (myChart.data.labels.length >= 20) {
                    myChart.data.labels.shift();
                    myChart.data.datasets[0].data.shift();
                    myChart.data.datasets[1].data.shift();
                }

                myChart.data.labels.push(timeLabel);
                myChart.data.datasets[0].data.push(data.temp_now);
                myChart.data.datasets[1].data.push(data.hum_now);

                myChart.update();
            }
        }
    }).fail(function() {
        console.error("Error trayendo datos");
    });
}

function initializeChart() {
    $.get(index, function(){
        const ctx = document.getElementById('myChart').getContext('2d');
    
    const data = {
        labels: [],
        datasets: [
            {
                label: 'Temperatura (°C)',
                data: [],
                borderColor: 'rgb(233, 169, 6)',
                lineTension: 0.5,
                backgroundColor: 'rgba(255, 99, 132, 0.2)',
                yAxisID: 'y',
            },
            {
                label: 'Humedad (%)',
                data: [],
                borderColor: 'rgba(0, 128, 120, 1)',
                backgroundColor: 'rgba(54, 162, 235, 0.2)',
                yAxisID: 'y1',
            }
        ]
    };

    const config = {
        type: 'line',
        data: data,
        options: {
            responsive: true,
            interaction: {
                mode: 'index',
                intersect: false,
            },
            stacked: false,
            plugins: {
                title: {
                    display: true,
                    text: 'Temperatura y Humedad',
                    color: 'rgb(255, 255, 255)'
                }
            },
            scales: {
                y: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    grid: {
                        drawOnChartArea: false, // Solo queremos que las líneas de la cuadrícula aparezcan en un eje
                    },
                },
            }
        },
    };

    myChart = new Chart(ctx, config);
    });
    
}

document.addEventListener('DOMContentLoaded', () => {
    initializeChart();
    setInterval(updateInterface, 5000);
});


