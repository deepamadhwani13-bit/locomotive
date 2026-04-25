package com.example.locomotiveapp

import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory

object RetrofitClient {
    // IMPORTANT: Replace this IP with your computer's local IPv4 address (e.g., 192.168.1.5)
    // Do NOT use localhost or 127.0.0.1, as the Android emulator/phone cannot reach it.
    // If using Android emulator, use http://10.0.2.2:5000/
    private const val BASE_URL = "http://10.0.2.2:5000/"

    val instance: ApiService by lazy {
        val retrofit = Retrofit.Builder()
            .baseUrl(BASE_URL)
            .addConverterFactory(GsonConverterFactory.create())
            .build()
        retrofit.create(ApiService::class.java)
    }
}
