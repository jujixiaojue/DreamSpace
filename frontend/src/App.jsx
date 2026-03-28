import { useState, useEffect, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import axios from 'axios'
import toast, { Toaster } from 'react-hot-toast'

const API_BASE = 'http://localhost:8080'

// 风格选项
const STYLES = [
  { id: 'dreamy', name: '梦幻', emoji: '✨', color: '#b388ff' },
  { id: 'nightmare', name: '噩梦', emoji: '🌑', color: '#ff4444' },
  { id: 'surreal', name: '超现实', emoji: '🔮', color: '#00ccff' },
  { id: 'romantic', name: '浪漫', emoji: '🌸', color: '#ff66b2' },
  { id: 'mysterious', name: '神秘', emoji: '🌙', color: '#8888cc' },
]

// 音色选项
const VOICES = [
  { id: 'zh-CN-XiaoxiaoNeural', name: '晓晓（女声）' },
  { id: 'zh-CN-YunxiNeural', name: '云希（男声）' },
  { id: 'zh-CN-XiaoyiNeural', name: '小艺（女声）' },
  { id: 'en-US-EmmaNeural', name: 'Emma（英文）' },
]

function App() {
  const [dreamText, setDreamText] = useState('')
  const [style, setStyle] = useState('dreamy')
  const [voice, setVoice] = useState('zh-CN-XiaoxiaoNeural')
  const [duration, setDuration] = useState(60)
  const [isGenerating, setIsGenerating] = useState(false)
  const [taskId, setTaskId] = useState(null)
  const [progress, setProgress] = useState(0)
  const [statusMessage, setStatusMessage] = useState('')
  const [videoUrl, setVideoUrl] = useState(null)
  const [showResult, setShowResult] = useState(false)
  const videoRef = useRef(null)

  // 轮询任务状态
  useEffect(() => {
    if (!taskId) return

    const poll = async () => {
      try {
        const res = await axios.get(`${API_BASE}/api/task/${taskId}`)
        const task = res.data
        setProgress(task.progress)
        setStatusMessage(task.message)

        if (task.status === 'completed') {
          setVideoUrl(`${API_BASE}/api/video/${taskId}`)
          setShowResult(true)
          setIsGenerating(false)
          toast.success('🎉 梦境视频生成完成！')
          clearInterval(interval)
        } else if (task.status === 'failed') {
          toast.error('生成失败: ' + task.message)
          setIsGenerating(false)
          clearInterval(interval)
        }
      } catch (e) {
        console.error('轮询失败:', e)
      }
    }

    const interval = setInterval(poll, 2000)
    return () => clearInterval(interval)
  }, [taskId])

  // 生成视频
  const handleGenerate = async () => {
    if (!dreamText.trim() || dreamText.length < 5) {
      toast.error('请输入至少5个字的梦境描述')
      return
    }

    setIsGenerating(true)
    setShowResult(false)
    setProgress(0)
    setVideoUrl(null)

    try {
      const res = await axios.post(`${API_BASE}/api/dream/generate`, {
        text: dreamText,
        style,
        voice,
        duration
      })
      setTaskId(res.data.task_id)
      toast.success('🌙 梦境任务已创建，开始生成...')
    } catch (e) {
      toast.error('创建任务失败，请检查后端服务是否启动')
      setIsGenerating(false)
    }
  }

  // 下载视频
  const handleDownload = () => {
    if (!videoUrl) return
    const a = document.createElement('a')
    a.href = videoUrl
    a.download = `dream_${taskId}.mp4`
    a.click()
  }

  return (
    <div style={styles.container}>
      <Toaster position="top-center" />

      {/* 标题 */}
      <motion.div
        initial={{ opacity: 0, y: -50 }}
        animate={{ opacity: 1, y: 0 }}
        style={styles.header}
      >
        <motion.div
          animate={{ rotate: 360 }}
          transition={{ duration: 20, repeat: Infinity, ease: 'linear' }}
          style={styles.moon}
        >
          🌙
        </motion.div>
        <h1 style={styles.title}>造梦空间</h1>
        <p style={styles.subtitle}>Dream Space — 将你的梦境化为真实</p>
      </motion.div>

      {/* 主内容 */}
      <div style={styles.main}>
        {/* 输入区域 */}
        <motion.div
          initial={{ opacity: 0, x: -50 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.2 }}
          style={styles.card}
        >
          <h2 style={styles.cardTitle}>🌟 描述你的梦境</h2>

          {/* 梦境输入 */}
          <textarea
            value={dreamText}
            onChange={(e) => setDreamText(e.target.value)}
            placeholder="昨晚我梦见自己漂浮在一片紫色的星海中，月亮变成了金色的门..."
            style={styles.textarea}
            maxLength={2000}
          />
          <div style={styles.charCount}>{dreamText.length} / 2000</div>

          {/* 风格选择 */}
          <div style={styles.optionGroup}>
            <label style={styles.label}>✨ 梦境风格</label>
            <div style={styles.styleGrid}>
              {STYLES.map((s) => (
                <motion.button
                  key={s.id}
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                  onClick={() => setStyle(s.id)}
                  style={{
                    ...styles.styleBtn,
                    borderColor: style === s.id ? s.color : 'transparent',
                    background: style === s.id ? `${s.color}22` : 'rgba(255,255,255,0.05)'
                  }}
                >
                  <span style={styles.styleEmoji}>{s.emoji}</span>
                  <span>{s.name}</span>
                </motion.button>
              ))}
            </div>
          </div>

          {/* 音色选择 */}
          <div style={styles.optionGroup}>
            <label style={styles.label}>🎙️ 配音音色</label>
            <select
              value={voice}
              onChange={(e) => setVoice(e.target.value)}
              style={styles.select}
            >
              {VOICES.map((v) => (
                <option key={v.id} value={v.id}>{v.name}</option>
              ))}
            </select>
          </div>

          {/* 时长选择 */}
          <div style={styles.optionGroup}>
            <label style={styles.label}>⏱️ 视频时长: {duration}秒</label>
            <input
              type="range"
              min={15}
              max={180}
              step={15}
              value={duration}
              onChange={(e) => setDuration(Number(e.target.value))}
              style={styles.slider}
            />
            <div style={styles.durationLabels}>
              <span>15秒</span>
              <span>180秒</span>
            </div>
          </div>

          {/* 生成按钮 */}
          <motion.button
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            onClick={handleGenerate}
            disabled={isGenerating}
            style={{
              ...styles.generateBtn,
              opacity: isGenerating ? 0.7 : 1
            }}
          >
            {isGenerating ? '🌙 生成中...' : '🚀 开始造梦'}
          </motion.button>
        </motion.div>

        {/* 进度/结果区域 */}
        <motion.div
          initial={{ opacity: 0, x: 50 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.3 }}
          style={styles.card}
        >
          <h2 style={styles.cardTitle}>🎬 生成结果</h2>

          {isGenerating && (
            <div style={styles.progressSection}>
              <div style={styles.progressBar}>
                <motion.div
                  style={{
                    ...styles.progressFill,
                    width: `${progress * 100}%`,
                    background: `linear-gradient(90deg, #6b4c9a, #b388ff)`
                  }}
                />
              </div>
              <p style={styles.progressText}>{statusMessage}</p>
              <p style={styles.progressPercent}>{(progress * 100).toFixed(0)}%</p>
            </div>
          )}

          <AnimatePresence>
            {showResult && videoUrl && (
              <motion.div
                initial={{ opacity: 0, scale: 0.8 }}
                animate={{ opacity: 1, scale: 1 }}
                style={styles.videoSection}
              >
                <video
                  ref={videoRef}
                  src={videoUrl}
                  controls
                  style={styles.video}
                  autoPlay
                />
                <motion.button
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                  onClick={handleDownload}
                  style={styles.downloadBtn}
                >
                  ⬇️ 下载视频
                </motion.button>
              </motion.div>
            )}
          </AnimatePresence>

          {!isGenerating && !showResult && (
            <div style={styles.placeholder}>
              <p style={styles.placeholderText}>
                👆 输入梦境描述<br/>点击「开始造梦」生成视频
              </p>
            </div>
          )}
        </motion.div>
      </div>

      {/* 底部 */}
      <p style={styles.footer}>
        Made with 🌙 by 造梦空间 | Powered by AI
      </p>
    </div>
  )
}

const styles = {
  container: {
    minHeight: '100vh',
    padding: '40px 20px',
    maxWidth: '1200px',
    margin: '0 auto',
  },
  header: {
    textAlign: 'center',
    marginBottom: '50px',
  },
  moon: {
    fontSize: '60px',
    marginBottom: '10px',
  },
  title: {
    fontSize: '48px',
    fontWeight: '700',
    background: 'linear-gradient(135deg, #b388ff, #e1bee7, #6b4c9a)',
    WebkitBackgroundClip: 'text',
    WebkitTextFillColor: 'transparent',
    marginBottom: '10px',
  },
  subtitle: {
    fontSize: '18px',
    color: 'rgba(255,255,255,0.6)',
  },
  main: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(400px, 1fr))',
    gap: '30px',
  },
  card: {
    background: 'rgba(255,255,255,0.05)',
    backdropFilter: 'blur(20px)',
    borderRadius: '24px',
    padding: '30px',
    border: '1px solid rgba(255,255,255,0.1)',
  },
  cardTitle: {
    fontSize: '20px',
    marginBottom: '20px',
    color: '#e1bee7',
  },
  textarea: {
    width: '100%',
    height: '150px',
    background: 'rgba(0,0,0,0.3)',
    border: '1px solid rgba(255,255,255,0.1)',
    borderRadius: '16px',
    padding: '16px',
    color: 'white',
    fontSize: '16px',
    resize: 'vertical',
    outline: 'none',
    fontFamily: 'inherit',
  },
  charCount: {
    textAlign: 'right',
    fontSize: '12px',
    color: 'rgba(255,255,255,0.4)',
    marginTop: '8px',
  },
  optionGroup: {
    marginTop: '20px',
  },
  label: {
    display: 'block',
    fontSize: '14px',
    color: 'rgba(255,255,255,0.7)',
    marginBottom: '10px',
  },
  styleGrid: {
    display: 'flex',
    flexWrap: 'wrap',
    gap: '10px',
  },
  styleBtn: {
    display: 'flex',
    alignItems: 'center',
    gap: '6px',
    padding: '10px 16px',
    borderRadius: '12px',
    border: '2px solid',
    background: 'rgba(255,255,255,0.05)',
    color: 'white',
    cursor: 'pointer',
    fontSize: '14px',
    transition: 'all 0.3s',
  },
  styleEmoji: {
    fontSize: '18px',
  },
  select: {
    width: '100%',
    padding: '12px 16px',
    background: 'rgba(0,0,0,0.3)',
    border: '1px solid rgba(255,255,255,0.1)',
    borderRadius: '12px',
    color: 'white',
    fontSize: '16px',
    outline: 'none',
  },
  slider: {
    width: '100%',
    accentColor: '#b388ff',
  },
  durationLabels: {
    display: 'flex',
    justifyContent: 'space-between',
    fontSize: '12px',
    color: 'rgba(255,255,255,0.4)',
    marginTop: '4px',
  },
  generateBtn: {
    width: '100%',
    padding: '16px',
    marginTop: '30px',
    background: 'linear-gradient(135deg, #6b4c9a, #b388ff)',
    border: 'none',
    borderRadius: '16px',
    color: 'white',
    fontSize: '18px',
    fontWeight: '600',
    cursor: 'pointer',
    transition: 'all 0.3s',
  },
  progressSection: {
    textAlign: 'center',
    padding: '40px 0',
  },
  progressBar: {
    width: '100%',
    height: '8px',
    background: 'rgba(255,255,255,0.1)',
    borderRadius: '4px',
    overflow: 'hidden',
    marginBottom: '20px',
  },
  progressFill: {
    height: '100%',
    borderRadius: '4px',
    transition: 'width 0.3s',
  },
  progressText: {
    fontSize: '16px',
    color: 'rgba(255,255,255,0.8)',
    marginBottom: '8px',
  },
  progressPercent: {
    fontSize: '24px',
    fontWeight: '700',
    color: '#b388ff',
  },
  videoSection: {
    textAlign: 'center',
  },
  video: {
    width: '100%',
    maxWidth: '400px',
    borderRadius: '16px',
    marginBottom: '20px',
  },
  downloadBtn: {
    padding: '12px 24px',
    background: 'linear-gradient(135deg, #6b4c9a, #b388ff)',
    border: 'none',
    borderRadius: '12px',
    color: 'white',
    fontSize: '16px',
    cursor: 'pointer',
  },
  placeholder: {
    textAlign: 'center',
    padding: '80px 20px',
    border: '2px dashed rgba(255,255,255,0.1)',
    borderRadius: '16px',
  },
  placeholderText: {
    color: 'rgba(255,255,255,0.4)',
    fontSize: '16px',
    lineHeight: '2',
  },
  footer: {
    textAlign: 'center',
    marginTop: '50px',
    color: 'rgba(255,255,255,0.3)',
    fontSize: '14px',
  },
}

export default App
