package com.example.locomotiveapp

import retrofit2.Call
import retrofit2.http.Body
import retrofit2.http.POST

data class ChatRequest(val prompt: String)
data class ChatResponse(val response: String, val error: String?)

interface ApiService {
    @POST("api/chat")
    fun sendChat(@Body request: ChatRequest): Call<ChatResponse>
}
