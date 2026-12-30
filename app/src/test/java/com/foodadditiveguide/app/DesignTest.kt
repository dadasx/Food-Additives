package com.foodadditiveguide.app

import androidx.compose.ui.unit.dp
import org.junit.Assert.*
import org.junit.Test

class DesignTest {
    @Test fun breakpointsUseAvailableWidth() {
        for ((width, band) in listOf(
            320 to WindowBand.Compact, 599 to WindowBand.Compact,
            600 to WindowBand.Medium, 839 to WindowBand.Medium,
            840 to WindowBand.Expanded, 1199 to WindowBand.Expanded,
            1200 to WindowBand.Large, 1599 to WindowBand.Large, 1600 to WindowBand.ExtraLarge
        )) {
            assertEquals(band, WindowBand.at(width.dp))
            assertEquals(width >= 840, band.listWidth != null)
            assertEquals(if (width < 600) 16.dp else 24.dp, band.margin)
        }
        assertEquals(360.dp, WindowBand.Expanded.listWidth)
        assertEquals(412.dp, WindowBand.Large.listWidth)
        assertEquals(48.dp, GuideTokens.touch)
    }
}
