document.addEventListener('DOMContentLoaded', () => {
    const costInput = document.getElementById('cost-jpy');
    const priceInput = document.getElementById('price-usd');
    const shippingInput = document.getElementById('shipping-jpy');
    const calcBtn = document.getElementById('calc-btn');
    const resultSpan = document.getElementById('profit-result');

    // New elements
    const rateDisplay = document.getElementById('current-rate');
    const fetchRateBtn = document.getElementById('fetch-rate-btn');

    let currentExchangeRate = 155; // Default fallback

    // Function to calculate profit
    const calculateProfit = () => {
        const cost = parseFloat(costInput.value) || 0;
        const priceUsd = parseFloat(priceInput.value) || 0;
        const shipping = parseFloat(shippingInput.value) || 0;

        const revenue = priceUsd * currentExchangeRate;
        const profit = revenue - cost - shipping;

        resultSpan.textContent = Math.floor(profit).toLocaleString(); // Round down for yen

        resultSpan.classList.remove('positive', 'negative');
        if (profit > 0) {
            resultSpan.classList.add('positive');
        } else if (profit < 0) {
            resultSpan.classList.add('negative');
        }

        // Voice Output
        speakProfit(profit);
    };

    // Function for Voice Output
    const speakProfit = (amount) => {
        if ('speechSynthesis' in window) {
            const roundedAmount = Math.floor(amount).toLocaleString(); // Add commas for better TTS? Actually TTS reads numbers better without commas usually, but let's try natural text.
            // Using standard integer for speech to avoid "comma" pronunciation issues if any, though modern TTS is smart. 
            // Let's use clean integer text.
            const textAmount = Math.floor(amount);

            const message = new SpeechSynthesisUtterance(`Your estimated profit is ${textAmount} yen.`);
            message.lang = 'en-US';
            message.rate = 1.0;
            window.speechSynthesis.speak(message);
        } else {
            console.log("Web Speech API not supported in this browser.");
        }
    };

    // Calculate button event
    calcBtn.addEventListener('click', calculateProfit);

    // Fetch Rate button event
    fetchRateBtn.addEventListener('click', async () => {
        fetchRateBtn.textContent = "取得中...";
        fetchRateBtn.disabled = true;

        try {
            const response = await fetch('https://api.exchangerate-api.com/v4/latest/USD');
            if (!response.ok) throw new Error('Network response was not ok');

            const data = await response.json();
            const rate = data.rates.JPY;

            currentExchangeRate = rate;
            rateDisplay.textContent = rate.toFixed(2); // Display with 2 decimals

            // Auto-recalculate if inputs are present
            calculateProfit();

            fetchRateBtn.textContent = "最新レートを取得";
        } catch (error) {
            console.error('Error fetching rate:', error);
            alert('レートの取得に失敗しました。デフォルト値(155円)を使用します。');
            fetchRateBtn.textContent = "最新レートを取得";
        } finally {
            fetchRateBtn.disabled = false;
        }
    });

    // Initial display
    rateDisplay.textContent = currentExchangeRate;
});
