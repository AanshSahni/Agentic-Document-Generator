import React, { useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import api from '../api';

function Workspace() {
    const location = useLocation();
    const navigate = useNavigate();
    const [state, setState] = useState(location.state || {});
    const [feedback, setFeedback] = useState('');
    const [loading, setLoading] = useState(false);

    const { plan, thread_id, type } = state;

    const handleGenerate = async () => {
        if (!feedback) return;
        setLoading(true);

        try {
            if (feedback.trim().toLowerCase() === 'ok') {
                // Finalize
                const response = await api.post('/finalize', {
                    thread_id,
                    type
                });
                // Download
                const filename = response.data.filename;
                const downloadUrl = `http://localhost:8000/download/${type}/${filename}`;
                window.location.href = downloadUrl;
                alert('Generation complete! Downloading file...');
                navigate('/home');
            } else {
                // Send feedback
                const response = await api.post('/feedback', {
                    thread_id,
                    type,
                    feedback
                });
                setState(prev => ({ ...prev, plan: response.data.plan }));
                setFeedback('');
            }
        } catch (err) {
            alert('Error: ' + (err.response?.data?.detail || err.message));
        } finally {
            setLoading(false);
        }
    };

    const renderPPTPreview = () => {
        if (!plan) return <p style={{ color: '#333' }}>No plan available.</p>;
        return (
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '2rem', justifyContent: 'center' }}>
                {plan.map((slide, idx) => (
                    <div key={idx} style={{
                        border: '1px solid #e0e0e0',
                        padding: '2rem',
                        width: '400px',
                        minHeight: '250px',
                        borderRadius: '12px',
                        background: '#ffffff',
                        boxShadow: '0 4px 6px rgba(0,0,0,0.1)',
                        display: 'flex',
                        flexDirection: 'column',
                        color: '#333'
                    }}>
                        <div style={{
                            fontSize: '0.8rem',
                            color: '#666',
                            marginBottom: '1rem',
                            textTransform: 'uppercase',
                            letterSpacing: '1px',
                            borderBottom: '1px solid #eee',
                            paddingBottom: '0.5rem'
                        }}>
                            Slide {idx + 1}: {slide.layout}
                        </div>
                        <h3 style={{ margin: '0 0 0.5rem 0', color: '#000', fontSize: '1.5rem' }}>{slide.title}</h3>
                        {slide.subtitle && <h4 style={{ margin: '0 0 1rem 0', color: '#555', fontWeight: 'normal' }}>{slide.subtitle}</h4>}
                        {slide.bullets && (
                            <ul style={{ paddingLeft: '1.5rem', margin: '0', color: '#444' }}>
                                {slide.bullets.map((b, i) => <li key={i} style={{ marginBottom: '0.5rem' }}>{b}</li>)}
                            </ul>
                        )}
                    </div>
                ))}
            </div>
        );
    };

    const renderDocPreview = () => {
        if (!plan) return <p style={{ color: '#333' }}>No plan available.</p>;
        return (
            <div style={{
                border: '1px solid #e0e0e0',
                padding: '3rem',
                borderRadius: '8px',
                background: '#ffffff',
                maxWidth: '800px',
                margin: '0 auto',
                boxShadow: '0 4px 12px rgba(0,0,0,0.05)',
                color: '#333',
                lineHeight: '1.6'
            }}>
                {plan.map((el, idx) => {
                    switch (el.type) {
                        case 'TITLE': return <h1 key={idx} style={{ color: '#000', borderBottom: '2px solid #eee', paddingBottom: '1rem' }}>{el.content}</h1>;
                        case 'HEADING_1': return <h2 key={idx} style={{ color: '#222', marginTop: '2rem' }}>{el.content}</h2>;
                        case 'HEADING_2': return <h3 key={idx} style={{ color: '#444', marginTop: '1.5rem' }}>{el.content}</h3>;
                        case 'PARAGRAPH': return <p key={idx} style={{ marginBottom: '1rem', color: '#333' }}>{el.content}</p>;
                        case 'BULLET_POINT': return <li key={idx} style={{ marginLeft: '1.5rem', marginBottom: '0.5rem', color: '#333' }}>{el.content}</li>;
                        default: return <p key={idx}>{el.content}</p>;
                    }
                })}
            </div>
        );
    };

    return (
        <div style={{ display: 'flex', height: '100vh', fontFamily: "'Inter', sans-serif" }}>
            {/* Preview Area */}
            <div style={{ flex: 1, padding: '2rem', overflowY: 'auto', background: '#f5f7fa' }}>
                <h2 style={{ marginBottom: '2rem', color: '#333', textAlign: 'center' }}>Preview ({type === 'ppt' ? 'Presentation' : 'Document'})</h2>
                {type === 'ppt' ? renderPPTPreview() : renderDocPreview()}
            </div>

            {/* Editor/Feedback Area */}
            <div style={{ width: '400px', padding: '2rem', borderLeft: '1px solid #e0e0e0', display: 'flex', flexDirection: 'column', background: '#ffffff' }}>
                <h3 style={{ color: '#333' }}>Editorial / Feedback</h3>
                <div style={{ flex: 1, marginBottom: '1rem', color: '#666' }}>
                    <p>Review the plan on the left. Enter feedback below to refine it, or type "ok" to finalize.</p>
                </div>
                <textarea
                    value={feedback}
                    onChange={(e) => setFeedback(e.target.value)}
                    placeholder="Write feedback here... (or write 'ok' to finalize)"
                    style={{
                        width: '100%',
                        height: '150px',
                        padding: '1rem',
                        marginBottom: '1rem',
                        borderRadius: '8px',
                        border: '1px solid #ccc',
                        fontFamily: 'inherit',
                        resize: 'vertical'
                    }}
                />
                <button
                    onClick={handleGenerate}
                    disabled={loading || !feedback}
                    style={{
                        padding: '1rem',
                        cursor: loading || !feedback ? 'not-allowed' : 'pointer',
                        background: loading || !feedback ? '#ccc' : '#007bff',
                        color: 'white',
                        border: 'none',
                        borderRadius: '8px',
                        fontSize: '1rem',
                        fontWeight: 'bold',
                        transition: 'background 0.2s'
                    }}
                >
                    {loading ? 'Processing...' : (type === 'ppt' ? 'Generate PPT' : 'Generate Doc')}
                </button>
            </div>
        </div>
    );
}

export default Workspace;
