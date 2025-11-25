import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../api';

function Home() {
    const [type, setType] = useState('ppt');
    const [topic, setTopic] = useState('');
    const [maxSlides, setMaxSlides] = useState(10);
    const [loading, setLoading] = useState(false);
    const navigate = useNavigate();

    const handleStart = async () => {
        setLoading(true);
        try {
            const response = await api.post('/generate', {
                type,
                topic,
                max_slides: parseInt(maxSlides)
            });
            navigate('/workspace', { state: { ...response.data, type } });
        } catch (err) {
            alert('Error starting generation: ' + (err.response?.data?.detail || err.message));
        } finally {
            setLoading(false);
        }
    };

    return (
        <div style={{ padding: '2rem', maxWidth: '600px', margin: '0 auto' }}>
            <h1>Create New Project</h1>
            <div style={{ marginBottom: '1rem' }}>
                <label>Type:</label>
                <select
                    value={type}
                    onChange={(e) => setType(e.target.value)}
                    style={{ width: '100%', padding: '0.5rem', marginTop: '0.5rem' }}
                >
                    <option value="ppt">PowerPoint Presentation</option>
                    <option value="doc">Word Document</option>
                </select>
            </div>
            <div style={{ marginBottom: '1rem' }}>
                <label>Topic:</label>
                <input
                    type="text"
                    value={topic}
                    onChange={(e) => setTopic(e.target.value)}
                    placeholder="Enter your topic..."
                    style={{ width: '100%', padding: '0.5rem', marginTop: '0.5rem' }}
                />
            </div>
            {type === 'ppt' && (
                <div style={{ marginBottom: '1rem' }}>
                    <label>Max Slides:</label>
                    <input
                        type="number"
                        value={maxSlides}
                        onChange={(e) => setMaxSlides(e.target.value)}
                        style={{ width: '100%', padding: '0.5rem', marginTop: '0.5rem' }}
                    />
                </div>
            )}
            <button
                onClick={handleStart}
                disabled={loading || !topic}
                style={{ padding: '0.5rem 1rem', cursor: 'pointer' }}
            >
                {loading ? 'Starting...' : 'Start Generation'}
            </button>
        </div>
    );
}

export default Home;
