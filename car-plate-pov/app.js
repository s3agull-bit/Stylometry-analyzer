document.addEventListener('DOMContentLoaded', () => {
    const video = document.getElementById('camera-feed');
    const canvas = document.getElementById('capture-canvas');
    const captureBtn = document.getElementById('capture-btn');
    const resultModal = document.getElementById('result-modal');
    const closeModalBtn = document.getElementById('close-modal');
    const retryBtn = document.getElementById('retry-btn');
    const saveBtn = document.getElementById('save-btn');
    const loadingOverlay = document.getElementById('loading-overlay');
    const capturedImage = document.getElementById('captured-image');
    const plateNumberDisplay = document.getElementById('plate-number');
    const confidenceFill = document.querySelector('.meter-fill');
    const confidenceVal = document.getElementById('confidence-val');

    // Mock Data Generator
    const generateMockPlate = () => {
        const letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";
        const numbers = "0123456789";

        let plate = "";
        for (let i = 0; i < 3; i++) plate += letters.charAt(Math.floor(Math.random() * letters.length));
        plate += " ";
        for (let i = 0; i < 4; i++) plate += numbers.charAt(Math.floor(Math.random() * numbers.length));

        return plate;
    };

    // Initialize Camera
    async function initCamera() {
        try {
            const stream = await navigator.mediaDevices.getUserMedia({
                video: {
                    facingMode: 'environment',
                    width: { ideal: 1280 },
                    height: { ideal: 720 }
                }
            });
            video.srcObject = stream;
        } catch (err) {
            console.error("Error accessing camera:", err);
            alert("Could not access camera. Please ensure you have granted permission.");
        }
    }

    // Capture Logic
    captureBtn.addEventListener('click', () => {
        // 1. Show loading
        loadingOverlay.classList.remove('hidden');

        // 2. Capture frame to canvas
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        const ctx = canvas.getContext('2d');
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

        // 3. Convert to image URL
        const imageUrl = canvas.toDataURL('image/png');
        capturedImage.src = imageUrl;

        // 4. Simulate Processing Delay
        setTimeout(() => {
            // Hide loading
            loadingOverlay.classList.add('hidden');

            // Show Result Modal
            resultModal.classList.remove('hidden');

            // Animate Result Data
            const mockPlate = generateMockPlate();
            const mockConfidence = Math.floor(Math.random() * (99 - 85) + 85); // 85-99%

            plateNumberDisplay.textContent = mockPlate;

            // Animate confidence bar
            setTimeout(() => {
                confidenceFill.style.width = `${mockConfidence}%`;
                confidenceVal.textContent = `${mockConfidence}%`;
            }, 100);

        }, 1500); // 1.5s simulated delay
    });

    // Reset / Close Modal
    const resetScan = () => {
        resultModal.classList.add('hidden');
        confidenceFill.style.width = '0%';
        plateNumberDisplay.textContent = "Scanning...";
    };

    closeModalBtn.addEventListener('click', resetScan);
    retryBtn.addEventListener('click', resetScan);

    saveBtn.addEventListener('click', () => {
        // Mock save action
        const originalText = saveBtn.textContent;
        saveBtn.textContent = "Saved!";
        saveBtn.style.background = "#00ff9d";
        saveBtn.style.color = "#000";

        setTimeout(() => {
            resetScan();
            setTimeout(() => {
                saveBtn.textContent = originalText;
                saveBtn.style.background = "";
                saveBtn.style.color = "";
            }, 500);
        }, 800);
    });

    // Start
    initCamera();
});
