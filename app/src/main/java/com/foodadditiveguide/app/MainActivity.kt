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
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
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

@Composable
fun GuideTheme(dark: Boolean, content: @Composable () -> Unit) {
    val palette = if (dark) darkColorScheme(
        primary = Color(0xFF9CE1BE), surface = Color(0xFF12221B), background = Color(0xFF0C1913),
        primaryContainer = Color(0xFF194E3C), onPrimaryContainer = Color(0xFFC6F6DF),
        onSurface = Color(0xFFEAF4EE), onSurfaceVariant = Color(0xFFB8CEC3)
    ) else lightColorScheme(
        primary = Color(0xFF17654B), primaryContainer = Color(0xFFD1EBDB),
        onPrimaryContainer = Color(0xFF10462E), surface = Color.White,
        background = Color(0xFFEAF4EE), onSurface = Color(0xFF172B24),
        onSurfaceVariant = Color(0xFF586B62)
    )
    MaterialTheme(colorScheme = palette, content = content)
}
