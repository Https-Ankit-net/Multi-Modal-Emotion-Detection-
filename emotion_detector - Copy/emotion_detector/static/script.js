// ============================================================================
// GLOBAL STATE
// ============================================================================

let cameraStream = null;
let predictionInterval = null;
let audioContext = null;
let analyser = null;
let animationId = null;
let audioFile = null;

// ============================================================================
// UTILITY FUNCTIONS
// ============================================================================

function updateStatus(message) {
    document.getElementById('statusMessage').textContent = message;
}

function showFaceResults(emotion) {
    const resultsDiv = document.getElementById('faceResults');
    document.getElementById('faceEmotion').textContent = emotion;
    resultsDiv.classList.remove('hidden');
    resultsDiv.classList.add('fade-in');
}

function showSpeechResults(emotion) {
    const resultsDiv = document.getElementById('speechResults');
    document.getElementById('speechEmotion').textContent = emotion;
    resultsDiv.classList.remove('hidden');
    resultsDiv.classList.add('fade-in');
}

function hideFaceResults() {
    document.getElementById('faceResults').classList.add('hidden');
}

function hideSpeechResults() {
    document.getElementById('speechResults').classList.add('hidden');
}

// ============================================================================
// CAMERA FUNCTIONS
// ============================================================================

async function startCamera() {
    try {
        updateStatus('Requesting camera access...');
        
        // Request camera access
        cameraStream = await navigator.mediaDevices.getUserMedia({
            video: { facingMode: 'user' },
            audio: false
        });

        const video = document.getElementById('cameraFeed');
        video.srcObject = cameraStream;

        // Enable prediction buttons
        document.getElementById('startPredictingBtn').disabled = false;
        document.getElementById('stopCameraBtn').disabled = false;
        document.getElementById('startCameraBtn').disabled = true;

        updateStatus('Camera started. Click "Start Predicting" to begin emotion detection.');
        
    } catch (error) {
        console.error('Error accessing camera:', error);
        updateStatus('Error: Could not access camera. Please check permissions.');
        alert('Could not access camera. Please check your browser permissions.');
    }
}

function stopCamera() {
    // Stop the camera stream
    if (cameraStream) {
        cameraStream.getTracks().forEach(track => track.stop());
        cameraStream = null;
    }

    // Stop prediction if running
    stopPredicting();

    // Reset buttons
    document.getElementById('startCameraBtn').disabled = false;
    document.getElementById('stopCameraBtn').disabled = true;
    document.getElementById('startPredictingBtn').disabled = true;
    document.getElementById('stopPredictingBtn').disabled = true;

    // Clear the emotion display
    document.getElementById('emotionDisplay').innerHTML = '<p>Camera stopped</p>';
    hideFaceResults();

    updateStatus('Camera stopped.');
}

// ============================================================================
// EMOTION PREDICTION FUNCTIONS
// ============================================================================

async function predictEmotion() {
    try {
        const canvas = document.getElementById('cameraCanvas');
        const video = document.getElementById('cameraFeed');
        const ctx = canvas.getContext('2d');

        // Set canvas size to match video
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;

        // Draw the current video frame to the canvas
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

        // Convert canvas to base64 image
        const imageData = canvas.toDataURL('image/jpeg');

        // Send to backend for analysis
        const response = await fetch('/api/analyze-face', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ image: imageData })
        });

        if (!response.ok) {
            throw new Error(`Server error: ${response.statusText}`);
        }

        const data = await response.json();
        const emotion = data.emotion || 'Unknown';

        // Update emotion display
        const emotionDisplay = document.getElementById('emotionDisplay');
        emotionDisplay.innerHTML = `<p>${emotion}</p>`;
        emotionDisplay.classList.add('pulse');

        // Show results
        showFaceResults(emotion);

    } catch (error) {
        console.error('Error predicting emotion:', error);
        document.getElementById('emotionDisplay').innerHTML = '<p>Error</p>';
    }
}

function startPredicting() {
    if (predictionInterval) return; // Already running

    document.getElementById('startPredictingBtn').disabled = true;
    document.getElementById('stopPredictingBtn').disabled = false;

    updateStatus('Predicting emotions... (Real-time detection active)');

    // Predict emotion every 500ms
    predictionInterval = setInterval(predictEmotion, 500);

    // Predict immediately
    predictEmotion();
}

function stopPredicting() {
    if (predictionInterval) {
        clearInterval(predictionInterval);
        predictionInterval = null;
    }

    document.getElementById('startPredictingBtn').disabled = false;
    document.getElementById('stopPredictingBtn').disabled = true;

    updateStatus('Prediction stopped.');
}

// ============================================================================
// IMAGE UPLOAD FUNCTIONS
// ============================================================================

function handleImageUpload(event) {
    const file = event.target.files[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = async (e) => {
        try {
            updateStatus('Analyzing uploaded image...');

            // Send image to backend
            const response = await fetch('/api/analyze-face', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ image: e.target.result })
            });

            if (!response.ok) {
                throw new Error(`Server error: ${response.statusText}`);
            }

            const data = await response.json();
            const emotion = data.emotion || 'Unknown';

            showFaceResults(emotion);
            updateStatus('Image analysis complete.');

        } catch (error) {
            console.error('Error analyzing image:', error);
            updateStatus('Error analyzing image.');
            alert('Error analyzing image: ' + error.message);
        }
    };

    reader.readAsDataURL(file);
}

// ============================================================================
// AUDIO UPLOAD FUNCTIONS
// ============================================================================

function handleAudioUpload(event) {
    const file = event.target.files[0];
    if (!file) return;

    audioFile = file;

    // Display file name and enable analyze button
    document.getElementById('audioStatus').innerHTML = `<p>File: ${file.name}</p>`;
    document.getElementById('analyzeAudioBtn').disabled = false;

    // Try to visualize the audio waveform
    visualizeAudioFile(file);

    updateStatus(`Audio file loaded: ${file.name}`);
}

function visualizeAudioFile(file) {
    const reader = new FileReader();
    reader.onload = async (e) => {
        try {
            if (!audioContext) {
                audioContext = new (window.AudioContext || window.webkitAudioContext)();
            }

            const arrayBuffer = e.target.result;
            const audioBuffer = await audioContext.decodeAudioData(arrayBuffer);

            // Draw the waveform
            drawWaveform(audioBuffer);

        } catch (error) {
            console.error('Error visualizing audio:', error);
        }
    };

    reader.readAsArrayBuffer(file);
}

function drawWaveform(audioBuffer) {
    const canvas = document.getElementById('audioCanvas');
    const ctx = canvas.getContext('2d');
    const width = canvas.width;
    const height = canvas.height;

    // Clear canvas
    ctx.fillStyle = '#f0f0f0';
    ctx.fillRect(0, 0, width, height);

    // Get audio data
    const rawData = audioBuffer.getChannelData(0);
    const samples = Math.floor(rawData.length / width);

    // Draw waveform
    ctx.strokeStyle = '#667eea';
    ctx.lineWidth = 2;
    ctx.beginPath();

    for (let i = 0; i < width; i++) {
        let sum = 0;
        for (let j = 0; j < samples; j++) {
            sum += Math.abs(rawData[i * samples + j]);
        }

        const average = sum / samples;
        const y = height / 2 - (average * height / 2);

        if (i === 0) {
            ctx.moveTo(i, y);
        } else {
            ctx.lineTo(i, y);
        }
    }

    ctx.stroke();
}

async function analyzeAudio() {
    if (!audioFile) {
        alert('Please upload an audio file first.');
        return;
    }

    try {
        updateStatus('Analyzing audio file...');
        document.getElementById('analyzeAudioBtn').disabled = true;

        // Create FormData for multipart upload
        const formData = new FormData();
        formData.append('audio', audioFile);

        // Send to backend
        const response = await fetch('/api/analyze-speech', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error || `Server error: ${response.statusText}`);
        }

        const data = await response.json();
        const emotion = data.emotion || 'Unknown';

        showSpeechResults(emotion);
        updateStatus('Audio analysis complete.');

    } catch (error) {
        console.error('Error analyzing audio:', error);
        updateStatus('Error analyzing audio.');
        alert('Error analyzing audio: ' + error.message);
    } finally {
        document.getElementById('analyzeAudioBtn').disabled = false;
    }
}

// ============================================================================
// EVENT LISTENERS
// ============================================================================

document.addEventListener('DOMContentLoaded', () => {
    // Camera buttons
    document.getElementById('startCameraBtn').addEventListener('click', startCamera);
    document.getElementById('stopCameraBtn').addEventListener('click', stopCamera);

    // Prediction buttons
    document.getElementById('startPredictingBtn').addEventListener('click', startPredicting);
    document.getElementById('stopPredictingBtn').addEventListener('click', stopPredicting);

    // Image upload
    document.getElementById('uploadImageBtn').addEventListener('click', () => {
        document.getElementById('imageInput').click();
    });
    document.getElementById('imageInput').addEventListener('change', handleImageUpload);

    // Audio upload
    document.getElementById('uploadAudioBtn').addEventListener('click', () => {
        document.getElementById('audioInput').click();
    });
    document.getElementById('audioInput').addEventListener('change', handleAudioUpload);

    // Audio analysis
    document.getElementById('analyzeAudioBtn').addEventListener('click', analyzeAudio);

    // Initial status
    updateStatus('Ready. Click "Start Camera" to begin.');
});

// ============================================================================
// CLEANUP ON PAGE UNLOAD
// ============================================================================

window.addEventListener('beforeunload', () => {
    if (cameraStream) {
        cameraStream.getTracks().forEach(track => track.stop());
    }
    if (predictionInterval) {
        clearInterval(predictionInterval);
    }
});

