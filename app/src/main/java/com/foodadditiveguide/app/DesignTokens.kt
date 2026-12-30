package com.foodadditiveguide.app

import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.style.LineBreak
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

object GuideTokens {
    val none = 0.dp
    val tight = 4.dp
    val related = 8.dp
    val gap = 12.dp
    val inset = 16.dp
    val roomy = 24.dp
    val touch = 48.dp
    val logo = 40.dp
    val progress = 24.dp
    val mark = RoundedCornerShape(12.dp)
    val card = RoundedCornerShape(16.dp)
    val readingWidth = 760.dp
    val spreadWidth = 1200.dp
}

enum class WindowBand(val margin: Dp, val listWidth: Dp? = null) {
    Compact(GuideTokens.inset),
    Medium(GuideTokens.roomy),
    Expanded(GuideTokens.roomy, 360.dp),
    Large(GuideTokens.roomy, 412.dp),
    ExtraLarge(GuideTokens.roomy, 412.dp);

    companion object {
        fun at(width: Dp) = when {
            width < 600.dp -> Compact
            width < 840.dp -> Medium
            width < 1200.dp -> Expanded
            width < 1600.dp -> Large
            else -> ExtraLarge
        }
    }
}

// Pages inside a pane use the surrounding grid's margin instead of adding a second inset.
val LocalPageMargin = staticCompositionLocalOf { GuideTokens.inset }
val shape = GuideTokens.card

// Balance short Traditional Chinese explanations without shrinking the text.
val usageText
    @Composable get() = MaterialTheme.typography.bodyLarge.copy(lineBreak = LineBreak.Heading)

@Composable
fun GuideTheme(dark: Boolean, content: @Composable () -> Unit) {
    val palette = if (dark) darkColorScheme(
        primary = Color(0xFF9CE1BE), onPrimary = Color(0xFF073926), surface = Color(0xFF12221B), background = Color(0xFF0C1913),
        secondary = Color(0xFF9CE1BE), onSecondary = Color(0xFF073926),
        secondaryContainer = Color(0xFF194E3C), onSecondaryContainer = Color(0xFFC6F6DF),
        outline = Color(0xFF879F92), outlineVariant = Color(0xFF41594E),
        primaryContainer = Color(0xFF194E3C), onPrimaryContainer = Color(0xFFC6F6DF),
        onSurface = Color(0xFFEAF4EE), onSurfaceVariant = Color(0xFFB8CEC3)
    ) else lightColorScheme(
        primary = Color(0xFF17654B), onPrimary = Color.White, secondary = Color(0xFF17654B),
        onSecondary = Color.White, secondaryContainer = Color(0xFFD1EBDB), onSecondaryContainer = Color(0xFF10462E),
        outline = Color(0xFF647970), outlineVariant = Color(0xFFB8CEC3),
        primaryContainer = Color(0xFFD1EBDB),
        onPrimaryContainer = Color(0xFF10462E), surface = Color.White,
        background = Color(0xFFEAF4EE), onSurface = Color(0xFF172B24),
        onSurfaceVariant = Color(0xFF52655C)
    )
    val type = Typography()
    MaterialTheme(colorScheme = palette, content = content, typography = type.copy(
        titleLarge = type.titleLarge.copy(fontSize = 20.sp, lineHeight = 28.sp),
        bodyLarge = type.bodyLarge.copy(letterSpacing = 0.sp),
        bodySmall = type.bodySmall.copy(lineBreak = LineBreak.Heading)
    ))
}
