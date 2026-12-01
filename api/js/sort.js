$(document).ready(function () {
    let currentSort = '';
    let searchTimer = null;

    function loadPosts() {
        $.ajax({
            url: '/posts/sort/',
            method: 'GET',
            data: {
                sort: currentSort,
                search: $('#search_input').val() || ''
            },
            success: function (html) {
                $('#posts_container').html(html);
            }
        });
    }

    $('.sort-btn').on('click', function () {
        currentSort = $(this).data('sort') || '';
        loadPosts();
    });

    $('#search_input').on('input', function () {
        clearTimeout(searchTimer);
        searchTimer = setTimeout(loadPosts, 300);
    });
});