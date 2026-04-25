package com.example.locomotiveapp

import android.content.Intent
import android.os.Bundle
import android.speech.RecognizerIntent
import android.speech.tts.TextToSpeech
import android.view.animation.AnimationUtils
import android.widget.Button
import android.widget.EditText
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import retrofit2.Call
import retrofit2.Callback
import retrofit2.Response
import java.util.*

class MainActivity : AppCompatActivity(), TextToSpeech.OnInitListener {

    private lateinit var tts: TextToSpeech
    private lateinit var tvChatLog: TextView
    private lateinit var etQuery: EditText
    private lateinit var btnMic: Button
    private val SPEECH_REQUEST_CODE = 200

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        // Initialize Android TextToSpeech engine
        tts = TextToSpeech(this, this)

        tvChatLog = findViewById(R.id.tvChatLog)
        etQuery = findViewById(R.id.etQuery)
        btnMic = findViewById(R.id.btnMic)
        
        val btnSendText = findViewById<Button>(R.id.btnSendText)
        val btnFaceMode = findViewById<Button>(R.id.btnFaceMode)
        val btnSmartMode = findViewById<Button>(R.id.btnSmartMode)
        val btnExit = findViewById<Button>(R.id.btnExit)

        btnMic.setOnClickListener {
            // Pulse animation
            val pulseAnim = AnimationUtils.loadAnimation(this, R.anim.pulse_anim)
            btnMic.startAnimation(pulseAnim)
            
            startVoiceRecognition()
        }

        btnSendText.setOnClickListener {
            val query = etQuery.text.toString().trim()
            if (query.isNotEmpty()) {
                appendLog("You: $query")
                sendToAi(query)
                etQuery.setText("")
            }
        }

        btnFaceMode.setOnClickListener {
            speakOut("Face scan simulated. Face detected successfully.")
            appendLog("System: Face detected successfully.")
        }
        
        btnSmartMode.setOnClickListener {
            speakOut("Smart Mode activated. Simulating face detection, then listening.")
            appendLog("System: Smart mode active. Listening for query...")
            startVoiceRecognition()
        }

        btnExit.setOnClickListener {
            speakOut("Shutting down the interface. Goodbye!")
            finishAffinity() // Closes all activities
        }
    }

    private fun startVoiceRecognition() {
        val intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
        intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
        intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE, Locale.getDefault())
        intent.putExtra(RecognizerIntent.EXTRA_PROMPT, "Listening to your query...")
        
        try {
            startActivityForResult(intent, SPEECH_REQUEST_CODE)
        } catch (e: Exception) {
            Toast.makeText(this, "Speech recognition not supported", Toast.LENGTH_SHORT).show()
        }
    }

    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        // Stop pulse animation
        btnMic.clearAnimation()
        
        if (requestCode == SPEECH_REQUEST_CODE && resultCode == RESULT_OK && data != null) {
            val result = data.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS)
            val spokenText = result?.get(0) ?: ""
            appendLog("You: $spokenText")
            sendToAi(spokenText)
        }
    }

    private fun sendToAi(prompt: String) {
        appendLog("System: Processing...")
        val request = ChatRequest(prompt)
        
        RetrofitClient.instance.sendChat(request).enqueue(object : Callback<ChatResponse> {
            override fun onResponse(call: Call<ChatResponse>, response: Response<ChatResponse>) {
                if (response.isSuccessful && response.body() != null) {
                    val aiAnswer = response.body()!!.response
                    appendLog("AI: $aiAnswer")
                    speakOut(aiAnswer)
                } else {
                    appendLog("System: Network error or bad response from backend.")
                }
            }

            override fun onFailure(call: Call<ChatResponse>, t: Throwable) {
                appendLog("System: Backend API offline. Please run the Flask server.")
                Toast.makeText(this@MainActivity, "Is Python Flask running?", Toast.LENGTH_LONG).show()
            }
        })
    }

    private fun appendLog(msg: String) {
        val currentText = tvChatLog.text.toString()
        tvChatLog.text = "$currentText\n\n$msg"
    }

    override fun onInit(status: Int) {
        if (status == TextToSpeech.SUCCESS) {
            tts.language = Locale.US
        }
    }

    private fun speakOut(text: String) {
        tts.speak(text, TextToSpeech.QUEUE_FLUSH, null, "")
    }

    override fun onDestroy() {
        if (::tts.isInitialized) {
            tts.stop()
            tts.shutdown()
        }
        super.onDestroy()
    }
}
