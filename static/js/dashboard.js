
let graficoTemperatura = null;
let graficoUmidade = null;
let graficoLuminosidade = null;


async function buscarDados() {
    try {
        const respostaResumo = await fetch("/api/resumo");
        const respostaLeituras = await fetch("/api/leituras");

        if (!respostaResumo.ok || !respostaLeituras.ok) {
            throw new Error("Falha ao consultar a API");
        }

        const resumo = await respostaResumo.json();
        const dadosLeituras = await respostaLeituras.json();

        atualizarIndicadores(resumo, dadosLeituras.leituras);
        atualizarTabela(dadosLeituras.leituras);
        atualizarGraficos(dadosLeituras.leituras);

    } catch (erro) {
        console.error("Erro ao buscar dados:", erro);
    }
}


function atualizarIndicadores(resumo, leituras) {
    document.getElementById("total-processados").textContent =
        resumo.eventos_processados;

    document.getElementById("total-invalidos").textContent =
        resumo.eventos_invalidos;

    if (leituras.length === 0) {
        return;
    }

    const mediaTemperatura = leituras.reduce(
        (soma, item) => soma + item.temperatura, 0
    ) / leituras.length;

    const mediaUmidade = leituras.reduce(
        (soma, item) => soma + item.umidade, 0
    ) / leituras.length;

    document.getElementById("temperatura-media").textContent =
        mediaTemperatura.toFixed(1) + " °C";

    document.getElementById("umidade-media").textContent =
        mediaUmidade.toFixed(1) + " %";
}


function atualizarTabela(leituras) {
    const tabela = document.getElementById("tabela-leituras");

    const recentes = [...leituras].reverse().slice(0, 10);

    if (recentes.length === 0) {
        tabela.innerHTML = `
            <tr>
                <td colspan="5">Nenhuma leitura disponível.</td>
            </tr>
        `;
        return;
    }

    tabela.innerHTML = recentes.map(item => `
        <tr>
            <td>${item.device_id}</td>
            <td>${Number(item.temperatura).toFixed(2)} °C</td>
            <td>${Number(item.umidade).toFixed(2)} %</td>
            <td>${Number(item.luminosidade).toFixed(2)}</td>
            <td>${new Date(item.timestamp).toLocaleString("pt-BR")}</td>
        </tr>
    `).join("");
}


function criarGrafico(elemento, rotulo, leituras, campo, unidade, existente) {
    if (existente) {
        existente.destroy();
    }

    const contexto = document.getElementById(elemento);

    return new Chart(contexto, {
        type: "line",

        data: {
            labels: leituras.map((item, indice) => `Leitura ${indice + 1}`),

            datasets: [{
                label: rotulo,
                data: leituras.map(item => item[campo]),
                borderWidth: 2,
                tension: 0.3,
                fill: false
            }]
        },

        options: {
            responsive: true,
            maintainAspectRatio: false,

            plugins: {
                legend: {
                    labels: {
                        color: "#e5e7eb"
                    }
                }
            },

            scales: {
                x: {
                    ticks: {
                        color: "#94a3b8"
                    }
                },

                y: {
                    title: {
                        display: true,
                        text: unidade,
                        color: "#94a3b8"
                    },

                    ticks: {
                        color: "#94a3b8"
                    }
                }
            }
        }
    });
}


function atualizarGraficos(leituras) {
    const dados = leituras.slice(-20);

    graficoTemperatura = criarGrafico(
        "graficoTemperatura",
        "Temperatura",
        dados,
        "temperatura",
        "°C",
        graficoTemperatura
    );

    graficoUmidade = criarGrafico(
        "graficoUmidade",
        "Umidade",
        dados,
        "umidade",
        "%",
        graficoUmidade
    );

    graficoLuminosidade = criarGrafico(
        "graficoLuminosidade",
        "Luminosidade",
        dados,
        "luminosidade",
        "lux",
        graficoLuminosidade
    );
}


// Primeira consulta ao carregar a página
buscarDados();

// Atualiza o painel a cada 15 segundos
setInterval(buscarDados, 15000);
