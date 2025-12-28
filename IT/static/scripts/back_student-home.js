document.addEventListener('DOMContentLoaded', () => {
    const attendanceStatusDivs = document.querySelectorAll('.attendance-status');

    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(position => {
            const latitude = position.coords.latitude;
            const longitude = position.coords.longitude;

            // Gửi vị trí này về backend
            fetch('/studentdashboard_ip', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    location: {
                        latitude: latitude,
                        longitude: longitude
                    }
                })
            })
                .then(response => response.json())
                .then(data => {
                    const statuses = [data.status1, data.status2];

                    attendanceStatusDivs.forEach((div, index) => {
                        const span = div.querySelector('span');
                        const status = statuses[index] || 'upcoming';

                        // Đặt lại lớp và nội dung của phần tử span
                        span.className = 'status';

                        // Cập nhật trạng thái dựa trên kết quả từ backend
                        if (status === 'present') {
                            span.textContent = '✔ Present';
                            span.classList.add('present');

                        } else if (status === 'free') {
                            span.textContent = '✔ Free';
                            span.classList.add('free');
                        } else if (status === 'presented') {

                            span.textContent = '✔ Present';
                            span.classList.add('present');

                        } else if (status === 'absent') {
                            span.textContent = '✘ Absent';
                            span.classList.add('absent');

                        } else if (status === 'err') {
                            span.textContent = '⚠ Unable to get location';
                            span.classList.add('error');

                        } else {
                            span.textContent = '⏳ Upcoming';
                            span.classList.add('upcoming');
                        }
                    });
                })
                .catch(error => {
                    console.error('Lỗi khi fetch status:', error);
                    // Nếu có lỗi khi gửi yêu cầu, thông báo lỗi
                    attendanceStatusDivs.forEach(div => {
                        const span = div.querySelector('span');
                        if (span) {
                            span.textContent = '⚠ Unable to get location';
                            span.className = 'status error';
                        }
                    });
                });
        }, error => {
            console.error('Không lấy được vị trí:', error.message);
            // Nếu có lỗi lấy vị trí, hiển thị thông báo lỗi
            attendanceStatusDivs.forEach(div => {
                const span = div.querySelector('span');
                if (span) {
                    span.textContent = '⚠ Unable to get location';
                    span.className = 'status error';
                }
            });
        });
    } else {
        console.error('Trình duyệt không hỗ trợ Geolocation.');
        // Nếu trình duyệt không hỗ trợ Geolocation, hiển thị thông báo lỗi
        attendanceStatusDivs.forEach(div => {
            const span = div.querySelector('span');
            if (span) {
                span.textContent = '⚠ Geolocation not supported';
                span.className = 'status error';
            }
        });
    }
});

