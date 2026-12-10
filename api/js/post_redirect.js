function PostClick(event) {
    if (event.target === this || event.target.classList.contains("post_images")) {
        window.location.href = this.dataset.href;
    }
}

$(document).ready(function (){
    $(document).on("click", ".post_box", PostClick);
});

