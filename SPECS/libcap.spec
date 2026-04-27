%bcond_with 32bit

Name:           libcap
Version:        2.76
Release:        1%{?dist}
Summary:        POSIX capabilities library
Summary(ru):    Библиотека для управления возможностями POSIX
License:        BSD-3-Clause OR GPL-2.0-only
URL:            https://sites.google.com/site/fullycapable/
Source0:        https://www.kernel.org/pub/linux/libs/security/linux-privs/libcap2/%{name}-%{version}.tar.xz

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

%description
libcap provides a library and command-line tools for working with Linux POSIX capabilities.
It allows programs to perform privileged operations without requiring full superuser privileges,
helping to fine-tune process permissions and improve system security.

%description -l ru
libcap предоставляет библиотеку и утилиты для работы с возможностями (capabilities) в Linux.
Она позволяет программам выполнять привилегированные операции без необходимости полного запуска
от имени суперпользователя, помогая точнее настраивать права процессов и улучшать безопасность.

%package        devel
Summary:        Development files for applications using libcap
Summary(ru):    Файлы для разработки приложений, использующих библиотеку libcap
Requires:       %{name} = %{version}-%{release}

%description devel
This subpackage contains header files and other development resources for building applications
that use libcap.

%description -l ru devel
Подпакет содержит заголовочные файлы и прочие ресурсы для разработки приложений, использующих libcap.

%if %{with 32bit}
%package_32bit
%endif

%prep
%autosetup

%build
if [ %{_host} != %{_build} ]; then
  MFLAGS="CC=%{_arch}-unknown-linux-gnu-gcc AR=%{_arch}-unknown-linux-gnu-ar RANLIB=%{_arch}-unknown-linux-gnu-ranlib BUILD_CC=gcc"
else
  MFLAGS=
fi

mkdir -pv build64
mkdir -pv build32
find . -mindepth 1 -maxdepth 1 ! -name build64 -exec cp -rv {} build64/ \;
find . -mindepth 1 -maxdepth 1 ! -name build32 -exec cp -rv {} build32/ \;

pushd build64
sed -i '/install -m.*STA/d' ../libcap/Makefile
sed -i 's:LIBDIR:PAM_&:g' pam_cap/Makefile
%make prefix=/usr lib=lib
popd

%if %{with 32bit}
pushd build32
make CC="gcc -m32 -march=i686"
popd
%endif

%install
pushd build64
%make prefix=%{buildroot}/usr lib=lib install
popd

%if %{with 32bit}
# RU: Установка 32-битной версии и правка путей pkgconfig выполняются как в исходном spec.
# EN: 32-bit installation and pkgconfig path adjustment are kept as in the original spec.
pushd build32
make CC="gcc -m32 -march=i686" lib=lib32 prefix=%{buildroot}/usr -C libcap install
sed -e "s|^libdir=.*|libdir=/usr/lib32|" -i %{buildroot}/usr/lib32/pkgconfig/lib{cap,psx}.pc
chmod -v 755 %{buildroot}/usr/lib32/libcap.so.2.76
find %{buildroot}/usr/lib32 -type f -name "*.so.*" -print -exec chmod -v 755 {} +
for lib in $(find %{buildroot}/usr/lib32 -type f -name "*.so.*"); do
if file "$lib" | grep -q "ELF 64-bit"; then
echo "ERROR: !!!Found a 64-bit library in /usr/lib32: $lib" >&2
file "$lib" >&2
exit 1;
fi;
done
popd
%endif

%ifarch aarch64
test -d %{buildroot}%{_libdir} && mv %{buildroot}%{_libdir} %{buildroot}%{_libdir}
%endif

chmod -v 755 %{buildroot}/usr/lib/libcap.so

%check
cd progs
# RU: В quicktest отключается проверка chroot, чтобы тесты проходили в сборочном окружении.
# EN: Disable the chroot check in quicktest to run within the build environment.
sed -i "s|pass_capsh --chroot=\$(/bin/pwd) ==||g" quicktest.sh
./quicktest.sh

%post -p /sbin/ldconfig
%postun -p /sbin/ldconfig

%files
%defattr(-,root,root)
%{_libdir}/libcap.so.*
%{_libdir}/libpsx.so.*
%{_mandir}/man1/*
%{_mandir}/man7/*
%{_mandir}/man8/*
%{_sbindir}/*

%files devel
%defattr(-,root,root)
%{_includedir}/*
%exclude %{_libdir}/libcap.a
%exclude %{_libdir}/libpsx.a
%{_libdir}/pkgconfig/*
%{_libdir}/libcap.so
%{_libdir}/libpsx.so
# %{_libdir}/security/pam_cap.so
%{_mandir}/man3/*
%{_mandir}/man5/*

%if %{with 32bit}
%files_32bit
%endif

%changelog
* Tue Jan 07 2025 NiceOS Team <niceos@ncsgp.ru> - 2.76-1
- Initial build for NICE OS
  Первая сборка для НАЙС.ОС
