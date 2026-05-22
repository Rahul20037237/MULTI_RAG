import React, { useEffect, useRef } from 'react';

interface AnimatedBackgroundProps {
  color?: string;
}

const AnimatedBackground: React.FC<AnimatedBackgroundProps> = ({ 
  color = '#FFFACD' // Light yellow default
}) => {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    // Set canvas size
    const resizeCanvas = () => {
      canvas.width = window.innerWidth;
      canvas.height = window.innerHeight;
    };
    resizeCanvas();
    window.addEventListener('resize', resizeCanvas);

    ctx.lineCap = 'round';
    ctx.lineWidth = 2;

    // Draw a single section of the pattern
    const drawSection = (x: number, y: number, angle: number, size: number, fillColor: string) => {
      const sThird = size / 3;
      const sSixth = size / 6;
      
      ctx.save();
      ctx.fillStyle = fillColor;
      ctx.strokeStyle = fillColor;
      ctx.translate(x, y);
      ctx.rotate(angle);
      ctx.beginPath();
      ctx.moveTo(0, 0);
      ctx.lineTo(sThird, -58.2);
      ctx.lineTo(sSixth, -87);
      ctx.lineTo(0, -58.2);
      ctx.lineTo(-sSixth, -87);
      ctx.lineTo(-sThird, -58.2);
      ctx.lineTo(0, 0);
      ctx.stroke();
      ctx.fill();
      ctx.restore();
    };

    // Draw one complete pattern unit
    const drawOne = (x: number, y: number, size: number) => {
      // Use light yellow variations for a subtle effect
      drawSection(x, y, 0, size, 'rgba(255, 250, 205, 0.3)'); // Light yellow
      drawSection(x, y, (2 * Math.PI) / 3, size, 'rgba(255, 255, 224, 0.2)'); // Lighter yellow
      drawSection(x, y, (4 * Math.PI) / 3, size, 'rgba(255, 248, 220, 0.25)'); // Cornsilk
    };

    // Main draw function
    const draw = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      
      // Fill background with light yellow
      ctx.fillStyle = color;
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      
      const size = 300;
      const sThirdSqrt3 = (size / 3) * Math.sqrt(3);
      const col = Math.ceil(canvas.width / size) + 1;
      const row = Math.ceil(canvas.height / (size * 0.5)) + 1;
      
      for (let x = 0; x < col; x++) {
        for (let y = 0; y < row; y++) {
          drawOne(x * size, y * sThirdSqrt3 - 50, size);
          drawOne(x * size + size * 0.5, y * sThirdSqrt3 + 88 - 50, size);
        }
      }
    };

    draw();

    return () => {
      window.removeEventListener('resize', resizeCanvas);
    };
  }, [color]);

  return (
    <canvas
      ref={canvasRef}
      className="fixed inset-0 w-full h-full -z-10"
      style={{ display: 'block' }}
    />
  );
};

export default AnimatedBackground;

// Made with Bob