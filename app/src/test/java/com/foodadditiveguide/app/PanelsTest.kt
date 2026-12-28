package com.foodadditiveguide.app

import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.unit.Density
import com.foodadditiveguide.app.data.*
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class)
@Config(sdk=[35])
class PanelsTest {
    // Register the isolated UI host in Robolectric, outside the shipping manifest.
    init {
        val context = androidx.test.core.app.ApplicationProvider.getApplicationContext<android.content.Context>()
        org.robolectric.Shadows.shadowOf(context.packageManager).addActivityIfNotPresent(
            android.content.ComponentName(context, androidx.activity.ComponentActivity::class.java)
        )
    }
    @get:Rule val compose=createComposeRule()
    @Test fun errorRetry() {
        var retries=0
        compose.setContent { GuideTheme(true) { DetailPage(DetailState(Phase.Error),emptyList(),null,rememberLawDate(),{ retries++ },{}) } }
        compose.onNodeWithText("重試").performClick()
        assertEquals(1,retries)
    }
    @Test fun longTitleUnknownAndSource() {
        val name="測試文字".repeat(10)
        val a=Additive(1,"test",name,null,"test",Substance.unknown,null,null,Review.reviewed,1,null,1)
        val d=Detail(a, emptyList(),emptyList(),emptyList(),emptyList(),emptyList(),emptyList(),emptyList(),emptyList(),emptyList(),emptyList())
        val source=Source(1,"TEST","TEST","TEST SOURCE","https://data.gov.tw/dataset/9640",null,null,1,null,null,"TEST","TEST","TEST")
        var opened=0L
        compose.setContent {
            CompositionLocalProvider(LocalDensity provides Density(LocalDensity.current.density,2f)) {
                GuideTheme(true) { DetailPage(DetailState(Phase.Content,d),listOf(source),null,rememberLawDate(),{}) { opened=it } }
            }
        }
        compose.onNodeWithText(name).assertIsDisplayed()
        val list=compose.onNode(hasScrollToIndexAction())
        list.performScrollToNode(hasText("U · 未知或尚未核實"))
        compose.onNodeWithText("U · 未知或尚未核實").assertIsDisplayed()
        list.performScrollToNode(hasText("TEST SOURCE"))
        compose.onNodeWithText("TEST SOURCE").performClick()
        assertEquals(1L,opened)
    }
    @Test fun offlineSource() {
        val url="https://data.gov.tw/dataset/9640"
        val source=Source(1,"TEST","TEST","TEST SOURCE",url,null,null,1,null,null,"TEST","TEST","TEST")
        compose.setContent { GuideTheme(false) { SourcePage(source,null,Phase.Content) {} } }
        compose.onNodeWithText(url).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("複製").performScrollTo().assertHasClickAction()
    }
}
