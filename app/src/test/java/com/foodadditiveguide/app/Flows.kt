package com.foodadditiveguide.app

import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(org.robolectric.RobolectricTestRunner::class)
@org.robolectric.annotation.Config(sdk = [35])
class FlowsTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()

    @Test fun rapidNavigationAndRestore() {
        val field=compose.onNode(hasSetTextAction())
        field.performTextReplacement("磷酸")
        field.performTextReplacement("Sodium")
        field.performTextReplacement("Ｅ２５０")
        field.assertTextContains("Ｅ２５０")
        compose.onNodeWithTag("categories").performClick()
        compose.onNode(hasScrollToIndexAction()).performScrollToNode(hasText("官方查詢入口"))
        compose.onNodeWithText("官方查詢入口").assertExists()
        compose.onNodeWithTag("search").performClick()
        compose.onNode(hasSetTextAction()).assertTextContains("Ｅ２５０")
        compose.onNodeWithContentDescription("清除").performClick()
        compose.onNode(hasSetTextAction()).assertTextContains("")
    }
    @Test fun darkSettings() {
        compose.onNodeWithText("設定").performClick()
        compose.onNodeWithText("深色").performScrollTo().performClick()
        compose.waitUntil(9000) {
            compose.onAllNodes(hasText("深色") and isSelected()).fetchSemanticsNodes().isNotEmpty()
        }
        compose.onNodeWithText("跟隨系統").performClick()
    }
}
