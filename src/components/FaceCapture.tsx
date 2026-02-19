import { useRef, useState, useEffect } from 'react';
import { Camera, CheckCircle, XCircle } from 'lucide-react';

interface FaceCaptureProps {
  onCapture: (embedding: string) => void;
}

export function FaceCapture({ onCapture }: FaceCaptureProps) {
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [stream, setStream] = useState<MediaStream | null>(null);
  const [capturing, setCapturing] = useState(false);
  const [status, setStatus] = useState<'idle' | 'success' | 'error'>('idle');
  const [message, setMessage] = useState('');

  useEffect(() => {
    startCamera();
    return () => {
      if (stream) {
        stream.getTracks().forEach(track => track.stop());
      }
    };
  }, []);

  async function startCamera() {
    try {
      const mediaStream = await navigator.mediaDevices.getUserMedia({
        video: { width: 640, height: 480 },
      });
      setStream(mediaStream);
      if (videoRef.current) {
        videoRef.current.srcObject = mediaStream;
      }
    } catch (error) {
      setStatus('error');
      setMessage('Unable to access camera. Please check permissions.');
    }
  }

  async function captureAndProcess() {
    if (!videoRef.current || !canvasRef.current) return;

    setCapturing(true);
    setStatus('idle');
    setMessage('Processing face...');

    const canvas = canvasRef.current;
    const video = videoRef.current;

    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    ctx.drawImage(video, 0, 0);

    const imageData = canvas.toDataURL('image/jpeg');

    try {
      const response = await fetch('http://localhost:5000/api/camera/capture-face', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ image: imageData }),
      });

      const result = await response.json();

      if (response.ok && result.success) {
        setStatus('success');
        setMessage('Face captured successfully!');
        onCapture(result.embedding);
      } else {
        setStatus('error');
        setMessage(result.error || 'Face detection failed');
      }
    } catch (error) {
      setStatus('error');
      setMessage('Failed to process face. Please try again.');
    } finally {
      setCapturing(false);
    }
  }

  return (
    <div className="space-y-4">
      <div className="relative bg-gray-900 rounded-lg overflow-hidden">
        <video
          ref={videoRef}
          autoPlay
          playsInline
          className="w-full h-64 object-cover"
        />
        <canvas ref={canvasRef} className="hidden" />

        {status === 'success' && (
          <div className="absolute top-4 right-4 bg-green-500 text-white p-2 rounded-full">
            <CheckCircle size={24} />
          </div>
        )}

        {status === 'error' && (
          <div className="absolute top-4 right-4 bg-red-500 text-white p-2 rounded-full">
            <XCircle size={24} />
          </div>
        )}
      </div>

      <button
        onClick={captureAndProcess}
        disabled={capturing || status === 'success'}
        className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white py-3 rounded-lg font-medium flex items-center justify-center gap-2 transition-colors"
      >
        <Camera size={20} />
        {capturing ? 'Processing...' : status === 'success' ? 'Face Captured' : 'Capture Face'}
      </button>

      {message && (
        <p
          className={`text-sm text-center ${
            status === 'success'
              ? 'text-green-600'
              : status === 'error'
              ? 'text-red-600'
              : 'text-gray-600'
          }`}
        >
          {message}
        </p>
      )}

      <p className="text-xs text-gray-500 text-center">
        Position your face in the center of the frame and click capture
      </p>
    </div>
  );
}
