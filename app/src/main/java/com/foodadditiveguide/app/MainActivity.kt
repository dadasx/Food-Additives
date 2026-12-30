package com.foodadditiveguide.app

import android.app.Application
import android.content.Context
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.activity.viewModels
import androidx.lifecycle.createSavedStateHandle
import androidx.lifecycle.viewmodel.initializer
import androidx.lifecycle.viewmodel.viewModelFactory
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.foodadditiveguide.app.data.*
import androidx.datastore.preferences.preferencesDataStore

private val Context.settings by preferencesDataStore("settings")
class AppContainer(context: Context) {
    val repository by lazy { CatalogRepository(Seed.open(context).catalog()) }
    val preferences = context.settings
}
class GuideApp : Application() {
    val container by lazy { AppContainer(this) }
}
class MainActivity : ComponentActivity() {
    private val model by viewModels<GuideViewModel> {
        viewModelFactory {
            initializer { GuideViewModel((application as GuideApp).container, createSavedStateHandle()) }
        }
    }
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            val mode = model.mode.collectAsStateWithLifecycle().value
            GuideTheme(if (mode == "system") isSystemInDarkTheme() else mode == "dark") {
                Guide(model, mode)
            }
        }
    }
}
