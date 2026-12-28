package com.foodadditiveguide.app

import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import android.content.Intent
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.Shadows.shadowOf

@RunWith(org.robolectric.RobolectricTestRunner::class)
@org.robolectric.annotation.Config(sdk=[35])
class UploadFlowTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()

    @Test fun sourceDisclosureAndBrowserIntent() {
        compose.onNodeWithText("線上查證").performClick()
        compose.onNodeWithText("官方查詢入口").assertIsDisplayed()
        compose.onNodeWithText("返回").performClick()
        val field=compose.onNode(hasSetTextAction())
        field.performTextReplacement("蔗糖酯")
        fun waitFor(text:String) {
            compose.waitUntil(15000) {
                compose.mainClock.advanceTimeBy(100)
                compose.onAllNodes(hasText(text,substring=true)).fetchSemanticsNodes().isNotEmpty()
            }
        }
        waitFor("找到 1 項")
        val list = compose.onNode(hasScrollToIndexAction())
        list.performScrollToNode(hasText("脂肪酸蔗糖酯"))
        compose.onNodeWithText("脂肪酸蔗糖酯").performClick()
        waitFor("品項詳情")
        waitFor("Sucrose Fatty Acid Ester")
        list.performScrollToNode(hasText("准用狀態與施行日未知",substring=true))
        list.performScrollToNode(hasText(".pdf",substring=true))
        compose.onNodeWithText(".pdf",substring=true).performClick()
        val intent = shadowOf(compose.activity).nextStartedActivity
        assertEquals(Intent.ACTION_VIEW,intent.action)
        assertEquals("consumer.fda.gov.tw",intent.data!!.host)
        assertTrue(intent.data!!.path!!.contains("脂肪酸蔗糖酯"))
        assertNull(intent.data!!.query)
        list.performScrollToNode(hasText("附表一 · 第 16 類 乳化劑"))
        compose.onNodeWithText("附表一 · 第 16 類 乳化劑").performClick()
        compose.onNodeWithText("資料來源").assertIsDisplayed()
        compose.onNodeWithContentDescription("返回").performClick()
        compose.onNodeWithContentDescription("返回").performClick()
        compose.onNode(hasScrollToIndexAction()).performScrollToIndex(0)
        compose.onNode(hasSetTextAction()).assertTextContains("蔗糖酯")
    }
}
