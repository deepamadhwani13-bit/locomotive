package com.example.locomotiveapp

import android.content.Intent
import android.os.Bundle
import android.speech.RecognizerIntent
import android.widget.Button
import android.widget.EditText
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import java.util.*

class LoginActivity : AppCompatActivity() {

    private lateinit var tvStatus: TextView
    private lateinit var etTextLogin: EditText
    private val SPEECH_REQUEST_CODE = 100

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_login)

        tvStatus = findViewById(R.id.tvLoginStatus)
        etTextLogin = findViewById(R.id.etTextLogin)
        val btnVoice = findViewById<Button>(R.id.btnVoiceLogin)
        val btnText = findViewById<Button>(R.id.btnTextLogin)
        val btnFace = findViewById<Button>(R.id.btnFaceLogin)

        btnVoice.setOnClickListener {
            startVoiceRecognition()
        }

        btnText.setOnClickListener {
            val input = etTextLogin.text.toString().trim()
            if (input.equals("login", ignoreCase = true)) {
                loginSuccess()
            } else {
                Toast.makeText(this, "Incorrect passcode", Toast.LENGTH_SHORT).show()
                tvStatus.text = "Incorrect passcode. Try again."
            }
        }

        btnFace.setOnClickListener {
            // For MVP, we simulate face recognition success immediately
            // Full implementation would invoke CameraX and ML Kit Face Detection here
            Toast.makeText(this, "Simulating Face Detection...", Toast.LENGTH_SHORT).show()
            loginSuccess()
        }
    }

    private fun startVoiceRecognition() {
        val intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
        intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
        intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE, Locale.getDefault())
        intent.putExtra(RecognizerIntent.EXTRA_PROMPT, "Say 'login' to authenticate")
        
        try {
            startActivityForResult(intent, SPEECH_REQUEST_CODE)
        } catch (e: Exception) {
            Toast.makeText(this, "Your device doesn't support speech input", Toast.LENGTH_SHORT).show()
        }
    }

    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        if (requestCode == SPEECH_REQUEST_CODE && resultCode == RESULT_OK && data != null) {
            val result = data.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS)
            val spokenText = result?.get(0) ?: ""
            if (spokenText.contains("login", ignoreCase = true)) {
                loginSuccess()
            } else {
                tvStatus.text = "You said: '$spokenText'. Voice login failed."
            }
        }
    }

    private fun loginSuccess() {
        val intent = Intent(this, MainActivity::class.java)
        startActivity(intent)
        finish() // Close login activity
    }
}
