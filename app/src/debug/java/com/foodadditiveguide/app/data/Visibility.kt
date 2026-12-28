package com.foodadditiveguide.app.data

internal const val VISIBLE = """(a.review_status='reviewed' OR (a.review_status='needs_review' AND
        EXISTS(SELECT 1 FROM catalog_meta WHERE key='preview' AND value='upload_names')))"""
