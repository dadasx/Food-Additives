package com.foodadditiveguide.app

import android.graphics.Bitmap
import androidx.activity.ComponentActivity
import androidx.compose.foundation.layout.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.asAndroidBitmap
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.unit.Density
import androidx.compose.ui.unit.dp
import androidx.lifecycle.SavedStateHandle
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import java.io.File
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

/** Render the shipping Compose tree on Android. No network, fixtures, or device preference changes. */
@RunWith(AndroidJUnit4::class)
class GuideVisualTest {
    @get:Rule val compose = createAndroidComposeRule<ComponentActivity>()

    @Test fun responsiveUsage() {
        val app = compose.activity.application as GuideApp
        val export = InstrumentationRegistry.getArguments().getString("guideScreens") == "true"
        var width by mutableIntStateOf(320)
        var height by mutableIntStateOf(533)
        var scale by mutableFloatStateOf(1f)
        var dark by mutableStateOf(false)
        compose.setContent {
            val model = viewModel { GuideViewModel(app.container, SavedStateHandle(mapOf("query" to "玉米糖膠"))) }
            CompositionLocalProvider(LocalDensity provides Density(1f, scale)) {
                Box(Modifier.size(width.dp, height.dp).testTag("frame")) {
                    GuideTheme(dark) { Guide(model, if (dark) "dark" else "light") }
                }
            }
        }
        fun awaitText(text: String) {
            compose.waitUntil(120000) {
                compose.onAllNodes(hasText(text, substring=true)).fetchSemanticsNodes().isNotEmpty()
            }
        }
        fun capture(name: String) {
            compose.waitForIdle()
            if (!export) return
            val bitmap = compose.onNodeWithTag("frame").captureToImage().asAndroidBitmap()
            File(app.cacheDir, "guide-$name.png").outputStream().use {
                check(bitmap.compress(Bitmap.CompressFormat.PNG, 100, it))
            }
        }
        awaitText("找到 1 項")
        val title = hasText("玉米糖膠") and !hasSetTextAction()
        compose.onNode(title).assertIsDisplayed()
        capture("narrow")
        compose.runOnIdle { width = 390; height = 820 }
        compose.onNodeWithText("讓液體更濃稠", substring=true).assertIsDisplayed()
        compose.onNodeWithText("冰淇淋原料", substring=true).assertIsDisplayed()
        capture("phone")
        compose.onNode(title).performClick()
        awaitText("用途出處")
        capture("detail")
        val list = compose.onNode(hasScrollToIndexAction())
        list.performScrollToNode(hasText("個別用途的准用狀態尚未核實",substring=true))
        compose.onNodeWithText("E 415",substring=true).assertExists()
        capture("codes")
        list.performScrollToNode(hasText("查看使用限制與類別備註"))
        compose.onNodeWithText("查看使用限制與類別備註").performClick()
        list.performScrollToNode(hasText("收合類別備註"))
        capture("law")
        compose.onNodeWithText("收合類別備註").performClick()
        list.performScrollToNode(hasText("健康證據與注意事項"))
        list.performScrollToNode(hasText("查閱評估來源",substring=true))
        capture("evidence")
        list.performScrollToNode(hasText("是長期每日攝入",substring=true))
        capture("assessment")
        list.performScrollToIndex(0)
        compose.runOnIdle { scale = 2f; dark = true }
        compose.onNodeWithText("讓液體更濃稠", substring=true).assertIsDisplayed()
        capture("large-text")
        compose.runOnIdle { width = 920; height = 820; scale = 1f; dark = false }
        if (compose.onNodeWithTag("frame").fetchSemanticsNode().size.width >= 840) {
            compose.onNode(hasSetTextAction()).assertTextContains("玉米糖膠")
            compose.onNodeWithText("用途出處", substring=true).assertIsDisplayed()
            capture("wide")
            compose.onNodeWithTag("categories").performClick()
            awaitText("防腐劑")
            capture("categories")
            compose.onNodeWithTag("settings").performClick()
            awaitText("深色")
            capture("settings")
        }
    }
}
