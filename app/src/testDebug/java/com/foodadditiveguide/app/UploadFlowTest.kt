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

    @Test fun usesVisibleOnResultAndDetail() {
        compose.onNode(hasSetTextAction()).performTextReplacement("果膠")
        val list = compose.onNode(hasScrollToIndexAction())
        compose.waitUntil(15000) {
            compose.mainClock.advanceTimeBy(100)
            compose.onAllNodes(hasText("找到 1 項")).fetchSemanticsNodes().isNotEmpty()
        }
        list.performScrollToNode(hasText("另有 1 種作用", substring=true))
        compose.onNodeWithText("蘋果醬、無花果醬",substring=true).assertExists()
        compose.onNodeWithText("另有 1 種作用",substring=true).performClick()
        compose.waitUntil(15000) {
            compose.mainClock.advanceTimeBy(100)
            compose.onAllNodes(hasText("加拿大例子",substring=true)).fetchSemanticsNodes().size == 2
        }
        list.performScrollToNode(hasText("減少油水分離",substring=true))
        compose.onNodeWithText("法式沙拉醬",substring=true).assertExists()
        compose.onNodeWithContentDescription("返回").performClick()
        list.performScrollToIndex(0)
        compose.onNode(hasSetTextAction()).assertTextContains("果膠")
    }

    @Test fun settingsShowsAmendmentsSeparately() {
        compose.waitUntil(15000) {
            compose.mainClock.advanceTimeBy(100)
            compose.onAllNodes(hasText("找到 730 項",substring=true)).fetchSemanticsNodes().isNotEmpty()
        }
        compose.onNodeWithTag("settings").performClick()
        val list = compose.onNode(hasScrollToIndexAction())
        val dates = "第 4 條分期施行日期"
        list.performScrollToNode(hasText(dates))
        compose.onNodeWithText(dates).performClick()
        compose.onNodeWithText("2018-06-19 修正 → 2019-07-01",substring=true).assertExists()
        compose.onNodeWithText("2025-05-07 修正 → 2027-07-01",substring=true).assertExists()
        compose.onNodeWithText("收合施行日期").performClick()
        compose.onNodeWithText("2027-07-01",substring=true).assertDoesNotExist()
    }

    @Test fun scopedNoticeOnDetail() {
        compose.onNode(hasSetTextAction()).performTextReplacement("棕櫚蠟")
        compose.waitUntil(15000) {
            compose.mainClock.advanceTimeBy(100)
            compose.onAllNodes(hasText("找到 1 項",substring=true)).fetchSemanticsNodes().isNotEmpty()
        }
        val list = compose.onNode(hasScrollToIndexAction())
        val result = hasText("棕櫚蠟") and !hasSetTextAction()
        list.performScrollToNode(result)
        compose.onNode(result).performClick()
        compose.waitUntil(15000) {
            compose.mainClock.advanceTimeBy(100)
            compose.onAllNodes(hasText("Carnauba Wax",substring=true)).fetchSemanticsNodes().isNotEmpty()
        }
        list.performScrollToNode(hasText("現行規定 · 2025-05-07 起"))
        list.performScrollToNode(hasText("木瓜之水果，用量為200 mg/kg以下",substring=true))
        list.performScrollToNode(hasText("口香糖，用量為1,200 mg/kg以下",substring=true))
        list.performScrollToNode(hasText("與 CSV 有文字差異",substring=true))
    }

    @Test fun amendmentsToDetailAndBack() {
        compose.waitUntil(15000) {
            compose.mainClock.advanceTimeBy(100)
            compose.onAllNodes(hasText("法規修正")).fetchSemanticsNodes().isNotEmpty()
        }
        compose.onNodeWithText("法規修正").performClick()
        val list = compose.onNode(hasScrollToIndexAction())
        list.performScrollToNode(hasText("全部 50"))
        list.performScrollToNode(hasText("08-260  檸檬酸鎂"))
        compose.onNodeWithText("08-260  檸檬酸鎂").performClick()
        compose.waitUntil(15000) {
            compose.mainClock.advanceTimeBy(100)
            compose.onAllNodes(hasText("檸檬酸鎂")).fetchSemanticsNodes().isNotEmpty()
        }
        list.performScrollToNode(hasText("每日鎂之用量不得高於350 mg",substring=true))
        list.performScrollToNode(hasText("查看附表一類別備註"))
        compose.onNodeWithText("查看附表一類別備註").performClick()
        list.performScrollToNode(hasText("特殊營養食品應先經",substring=true))
        compose.onNodeWithContentDescription("返回").performClick()
        compose.onNodeWithText("法規修正").assertIsDisplayed()
    }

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
        list.performScrollToNode(hasText("個別用途的准用狀態尚未核實",substring=true))
        list.performScrollToNode(hasText("§ 16002",substring=true))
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
